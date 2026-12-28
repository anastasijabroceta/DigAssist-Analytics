import pandas as pd

from config import MOVEMENTS_FILE, START_DATE, END_DATE


def main():

    columns = [
        "id",
        "datprom",
        "nalog_id",
        "nalogsifra",
        "nalogstorno_id",
        "robasifra",
        "robanaziv",
        "kolicina",
        "iznos",
        "status"
    ]

    data = pd.read_csv(
        MOVEMENTS_FILE,
        sep=";",
        usecols=columns,
        low_memory=False
    )

    data["datprom"] = pd.to_datetime(
        data["datprom"],
        format="mixed",
        errors="coerce"
    ).dt.normalize()

    data = data[
        data["datprom"].between(START_DATE, END_DATE)
    ].copy()

    print("Ukupan broj stavki u posmatranom periodu:")
    print(len(data))

    print("\nBroj popunjenih nalogstorno_id:")
    print(data["nalogstorno_id"].notna().sum())

    print("\nNajcesce vrijednosti nalogstorno_id:")
    print(
        data["nalogstorno_id"]
        .value_counts(dropna=False)
        .head(15)
    )

    storno = data[
        data["nalogstorno_id"].notna() &
        (data["nalogstorno_id"] != 0)
    ]

    print("\nBroj potencijalnih storno stavki:")
    print(len(storno))

    print("\nBroj razlicitih potencijalnih storno naloga:")
    print(storno["nalog_id"].nunique())

    print("\nPrimjeri potencijalnih storno stavki:")
    print(storno.head(20).to_string(index=False))

    print("\nBroj stavki sa negativnom kolicinom:")
    print((data["kolicina"] < 0).sum())

    print("\nVrijednosti statusa:")
    print(data["status"].value_counts(dropna=False))

    negative = data[data["kolicina"] < 0]

    print("\nStavke sa negativnom kolicinom:")
    print(negative.to_string(index=False))

    print("\nNegativne kolicine odabranih artikala:")
    print(
    negative[
        negative["robasifra"].isin([9681, 620, 7092])
    ].to_string(index=False)
    )


if __name__ == "__main__":
    main()