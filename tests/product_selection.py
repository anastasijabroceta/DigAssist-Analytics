
from config import PRODUCTS, START_DATE, END_DATE

from src.preprocessing.data_loader import (
    load_movements,
    load_receipts
)

from src.preprocessing.data_cleaner import (
    clean_movements,
    clean_receipts
)

from src.preprocessing.sales_processor import (
    group_movements,
    match_receipts,
    verify_receipts,
    extract_sales,
    filter_products,
    aggregate_daily_sales
)
from src.preprocessing.sales_processor import (
    complete_daily_sales
)

from src.preprocessing.coverage import (
    calculate_daily_coverage
)


def main():

    print("Ucitavanje robnih kretanja...", flush=True)
    movements = clean_movements(load_movements())

    print("Ucitavanje racuna...", flush=True)
    receipts = clean_receipts(load_receipts())

    # Povezivanje i verifikacija
    groups = group_movements(movements)
    matched = match_receipts(groups, receipts)
    verified = verify_receipts(matched)

    # Izdvajanje prodaje
    sales = extract_sales(movements, verified)

    # Izdvajanje odabranih proizvoda
    products = filter_products(sales)

    print("\nBroj izdvojenih stavki proizvoda:")
    print(len(products))

    print("\nIdentifikatori, nazivi i jedinice mjere:")
    print(
        products[
            ["robasifra", "roba_id",
             "robanaziv", "jedmeresifra"]
        ].drop_duplicates().to_string(index=False)
    )

    # Agregacija dnevne prodaje
    daily = aggregate_daily_sales(products)

    print("\nPrvih 10 redova dnevne prodaje:")
    print(daily.head(10).to_string(index=False))

    for code, name in PRODUCTS.items():

        product = daily[
            daily["product_code"] == code
        ]

        print("\n" + "=" * 40)
        print(name)
        print("=" * 40)

        print("Broj dana sa evidentiranom prodajom:")
        print(len(product))

        print("Ukupna prodata kolicina:")
        print(product["quantity"].sum())

        print("Najraniji datum:")
        print(product["date"].min())

        print("Najkasniji datum:")
        print(product["date"].max())

        print("Statistika dnevne prodaje:")
        print(product["quantity"].describe())

        coverage = calculate_daily_coverage(
        receipts,
        verified
    )

    complete = complete_daily_sales(
        daily,
        coverage
    )

    print("\nUkupan broj dnevnih vrijednosti:")
    print(len(complete))

    print("\nBroj vrijednosti po proizvodima:")
    print(complete.groupby("product_name").size())

    print("\nPreostale nedostajuce vrijednosti:")
    print(
        complete[
            complete["quantity"].isna()
        ].to_string(index=False)
    )

    print("\nBroj dana sa nultom prodajom:")
    print(
        complete[complete["quantity"] == 0]
        .groupby("product_name")
        .size()
    )


if __name__ == "__main__":
    main()
