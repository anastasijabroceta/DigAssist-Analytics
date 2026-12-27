import numpy as np
import pandas as pd

from config import (
    AMOUNT_TOLERANCE,
    PRODUCTS,
    START_DATE,
    END_DATE,
    CLOSED_DAYS,
    DAILY_SALES_FILE
)
def group_movements(movements):#movements – pojedinačne robne stavke

    #groupby-formira grupe redova koji imaju iste vrijednosti navedena tri atributa
    #agg-izvršava agregacione operacije nad svakom grupom
    #reset_index-Nakon groupby() operacije, Pandas koristi atribute grupisanja kao indekse rezultujuće tabele.vraćamo ih u obične kolone kako bismo kasnije lakše izvršili povezivanje
    groups = movements.groupby(
        ["year", "nalogsifra", "nalog_id"]
    ).agg( 
        total=("iznos", "sum"),
        items=("id", "size"),#Prebroj stavke dokumenta
        first=("day", "min"),#Pronađi najraniji datum stavke
        last=("day", "max"),#Pronađi najkasniji datum stavke
        invalid=("invalid", "any")#Provjeri da li postoji neispravna stavka
    ).reset_index()

    return groups

def match_receipts(groups, receipts):

    receipts = receipts.rename(columns={
        "number": "nalogsifra"
    })

    matched = groups.merge(#Govori Pandasu da spoji redove iz dvije tabele kada imaju iste vrijednosti godine i broja dokumenta
        receipts,
        on=["year", "nalogsifra"],
        how="inner",#jer nas zanimaju samo dokumenti za koje postoji odgovarajuće zaglavlje maloprodajnog računa.
        validate="many_to_one"
    )

    return matched
def verify_receipts(matched):

    verified = matched.copy()#verified – potvrđeni računi, sa ukupnim iznosima i brojem stavki.

    #1.Provera iznosa
    verified["amount_ok"] = np.isclose(
        verified["total"],
        verified["amount"],
        atol=AMOUNT_TOLERANCE,
        rtol=0
    ) & ~verified["invalid"]

    #2.Provera datuma
    verified["date_ok"] = ( #Ovdje provjeravamo da li su i najranija i najkasnija robna stavka evidentirane na isti dan kao račun.
    (verified["first"] == verified["date"]) &
    (verified["last"] == verified["date"])
)

    #3.Broj kandidata za isti racun
    verified["candidates"] = verified.groupby(
    ["year", "nalogsifra"]
)["nalog_id"].transform("size") #Sada za svaki red znamo koliko potencijalnih internih naloga odgovara istom računu

    #4. dozvoljeno odstupanje datuma(mogucnost naknadnog knjizenja prometa)
    close_date = (
    (verified["first"] - verified["date"])
    .dt.days.abs().le(1)
    &
    (verified["last"] - verified["date"])
    .dt.days.abs().le(1)
)
    #5. povezivanje svih uslova
    verified = verified[
    verified["amount_ok"] &
    (
        verified["date_ok"] |
        (
            (verified["candidates"] == 1) &
            close_date
        )
    )
].copy()

    #6.Uklanjanje dvosmislenih racuna
    verified = verified[
    ~verified.duplicated(
        ["year", "nalogsifra"],
        keep=False
    )
].copy()#Parametar keep=False označava sve redove koji pripadaju duplikatima, uključujući i prvi.Ne želimo proizvoljno odabrati jedan od njih, pa odbacujemo oba kandidata
    if verified.empty:
        raise ValueError("Nema potvrdjenih racuna.")

    return verified

def extract_sales(movements, verified):

    keys = ["year", "nalogsifra", "nalog_id"]

    sales = movements.merge(
        verified[keys + ["date"]],
        on=keys,
        how="inner",
        validate="many_to_one"
    )

    return sales

def filter_products(sales):

    products = sales.copy()

    products["robasifra"] = pd.to_numeric(
        products["robasifra"],
        errors="coerce"
    )

    products = products[
        products["robasifra"].isin(PRODUCTS.keys()) &
        products["date"].between(START_DATE, END_DATE)
    ].copy()

    return products

def aggregate_daily_sales(products):

    daily = products.groupby(
        ["date", "robasifra"]
    )["kolicina"].sum().reset_index()

    daily = daily.rename(columns={
        "robasifra": "product_code",
        "kolicina": "quantity"
    })

    daily["product_name"] = daily[
        "product_code"
    ].map(PRODUCTS)#map() uzima svaku vrijednost iz kolone product_code, pronalazi odgovarajući ključ u rječniku PRODUCTS i vraća njegovu vrijednost.

    return daily.sort_values(
        ["product_code", "date"]
    ).reset_index(drop=True)#Parametar drop=True odbacuje stare indekse i formira nove, počevši od nule, bez dodavanja nepotrebne kolone.


def complete_daily_sales(daily, coverage):

    all_days = pd.date_range(
        START_DATE,
        END_DATE,
        freq="D"
    )#dobijamo niz od 702 datuma

    full_index = pd.MultiIndex.from_product(#Dekartov proizvod dva skupa
        [all_days, PRODUCTS.keys()],
        names=["date", "product_code"]
    )

    complete = daily.set_index(#Metoda reindex() prilagođava postojeću tabelu novom indeksu
        ["date", "product_code"]
    ).reindex(full_index).reset_index()#Ako kombinacija datuma i proizvoda postoji, zadržava njenu količinu. Ako ne postoji, dodaje novi red sa vrijednošću NaN.

    complete["product_name"] = complete[
        "product_code"
    ].map(PRODUCTS)

    complete = complete.merge(#Svakom danu i proizvodu dodjeljujemo informaciju o pokrivenosti računa za taj dan
        coverage[["date", "coverage"]],
        on="date",
        how="left",
        validate="many_to_one"
    )
    
    # Dani kada prodavnica nije radila
    complete["closed"] = complete["date"].isin(
        pd.to_datetime(CLOSED_DAYS)
    )
     # Provjera da nema evidentiranih racuna
    # na potvrdjene neradne dane
    if complete.loc[
        complete["closed"], "coverage"
    ].notna().any():
        raise ValueError(
            "Postoje racuni na neradni dan."
        )
    
     # Nulta prodaja na neradne dane
    complete.loc[
        complete["closed"], "quantity"
    ] = 0

    # Nula samo kada imamo sve racune tog dana, ali nema stavki posmatranog proizvoda
    zero_sales = (
        complete["quantity"].isna() &
        (complete["coverage"] == 1)
    )

    complete.loc[zero_sales, "quantity"] = 0

     # Zavrsna provjera
    if complete["quantity"].isna().any():
        raise ValueError(
            "Postoje nerijesene nedostajuce vrijednosti."
        )

    return complete.sort_values(
        ["product_code", "date"]
    ).reset_index(drop=True)

#PRAVLJENJE POSEBNOG CSV FAJLA KOJI SADRZI SAMO KONACNIH 2106 REDOVA
def save_daily_sales(daily):

    DAILY_SALES_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    daily.to_csv(
        DAILY_SALES_FILE,
        index=False,
        encoding="utf-8"
    )