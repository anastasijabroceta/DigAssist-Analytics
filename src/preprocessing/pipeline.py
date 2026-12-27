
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
    aggregate_daily_sales,
    complete_daily_sales,
    save_daily_sales
)

from src.preprocessing.coverage import (
    calculate_daily_coverage
)


def run_preprocessing():

    print("Ucitavanje robnih kretanja...", flush=True)
    movements = clean_movements(load_movements())

    print("Ucitavanje racuna...", flush=True)
    receipts = clean_receipts(load_receipts())

    print("Povezivanje i verifikacija racuna...")
    groups = group_movements(movements)
    matched = match_receipts(groups, receipts)
    verified = verify_receipts(matched)

    print("Izdvajanje prodaje...")
    sales = extract_sales(movements, verified)

    print("Izdvajanje proizvoda...")
    products = filter_products(sales)

    print("Agregacija dnevne prodaje...")
    daily = aggregate_daily_sales(products)

    print("Kompletiranje vremenskih serija...")
    coverage = calculate_daily_coverage(
        receipts,
        verified
    )

    complete = complete_daily_sales(
        daily,
        coverage
    )

    print("Cuvanje obradjenih podataka...")
    save_daily_sales(complete)

    return complete
