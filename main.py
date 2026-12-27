
from config import DAILY_SALES_FILE

from src.preprocessing.pipeline import (
    run_preprocessing
)

from src.preprocessing.data_loader import (
    load_daily_sales
)


def main():

    if DAILY_SALES_FILE.exists():

        print("Ucitavanje obradjenih podataka...")
        daily = load_daily_sales()

    else:

        print("Pokretanje pripreme podataka...")
        daily = run_preprocessing()

    print("\nBroj dnevnih vrijednosti:")
    print(len(daily))

    print("\nBroj vrijednosti po proizvodima:")
    print(daily.groupby("product_name").size())

    print("\nNedostajuce kolicine:")
    print(daily["quantity"].isna().sum())

    print("\nBroj dana sa nultom prodajom:")
    print(
        daily[daily["quantity"] == 0]
        .groupby("product_name")
        .size()
    )

    print("\nUkupna prodaja po proizvodima:")
    print(
        daily.groupby("product_name")["quantity"]
        .sum()
    )


if __name__ == "__main__":
    main()
