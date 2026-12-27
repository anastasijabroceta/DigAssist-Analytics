from config import DAILY_SALES_FILE

from src.preprocessing.pipeline import run_preprocessing
from src.preprocessing.data_loader import load_daily_sales

from src.analysis.statistics import (
    calculate_statistics,
    calculate_weekday_statistics
)

from src.visualization.charts import (
    plot_time_series,
    plot_weekday_sales,
    plot_histogram,
    plot_boxplot
)


def main():

    if DAILY_SALES_FILE.exists():
        daily = load_daily_sales()
    else:
        daily = run_preprocessing()

    # Izbor proizvoda
    selected_product = 9681

    product_data = daily[
        daily["product_code"] == selected_product
    ].copy()

    # Statisticka analiza izabranog proizvoda
    statistics = calculate_statistics(product_data)

    weekday_statistics = calculate_weekday_statistics(
        product_data
    )

    print(statistics.round(2).T)

    print(
        weekday_statistics.round(2).to_string(index=False)
    )

    # Graficki prikazi
    plot_time_series(product_data).show()

    plot_weekday_sales(weekday_statistics).show()

    plot_histogram(product_data).show()

    plot_boxplot(product_data).show()


if __name__ == "__main__":
    main()