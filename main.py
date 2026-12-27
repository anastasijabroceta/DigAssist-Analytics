from config import DAILY_SALES_FILE

from src.preprocessing.pipeline import run_preprocessing
from src.preprocessing.data_loader import load_daily_sales

from src.analysis.statistics import (
    calculate_statistics,
    calculate_weekday_statistics
)


def main():

    if DAILY_SALES_FILE.exists():
        daily = load_daily_sales()
    else:
        daily = run_preprocessing()

    statistics = calculate_statistics(daily)

    print("\nDESKRIPTIVNA STATISTIKA:")
    print(statistics.round(2).T)

    weekday_statistics = calculate_weekday_statistics(daily)

    print("\nSTATISTIKA PO DANIMA U SEDMICI:")
    print(weekday_statistics.round(2).to_string(index=False))


if __name__ == "__main__":
    main()