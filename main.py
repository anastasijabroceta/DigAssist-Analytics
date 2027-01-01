from config import DAILY_SALES_FILE
from src.visualization.charts import plot_forecast_comparison
from src.models.holt_winters import holt_winters_forecast
from src.models.seasonal_naive import seasonal_naive_forecast
from src.evaluation.validation import walk_forward_validation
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
from src.evaluation.split import split_time_series
from src.analysis.seasonality import (
    decompose_series,
    calculate_strength
)

from src.visualization.charts import plot_stl
from config import PRODUCTS

from src.analysis.autocorrelation import calculate_acf
from src.visualization.charts import plot_acf

from src.analysis.autocorrelation import (
    calculate_acf,
    calculate_pacf
)

from src.visualization.charts import (
    plot_acf,
    plot_pacf
)
from src.analysis.stationarity import calculate_adf
import pandas as pd

from src.models.seasonal_naive import seasonal_naive_forecast

from src.evaluation.validation import walk_forward_validation
from src.models.seasonal_naive import seasonal_naive_forecast
from src.visualization.charts import plot_forecast_comparison
from src.models.holt_winters import holt_winters_forecast
models = {
    "Seasonal Naive": seasonal_naive_forecast,
    "Holt-Winters": holt_winters_forecast
}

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

    train, validation, test = split_time_series(product_data)

    for name, dataset in [
    ("TRENING", train),
    ("VALIDACIJA", validation),
    ("TEST", test)
    ]:
        print(f"\n{name}")
        print(f"Broj dana: {len(dataset)}")
        print(f"Pocetak: {dataset['date'].min().date()}")
        print(f"Kraj: {dataset['date'].max().date()}")

    # STL dekompozicija trening skupa

    result = decompose_series(train)

    strength = calculate_strength(result)

    print("\nSTL DEKOMPOZICIJA:")

    print(
    f"Jacina sezonalnosti: "
    f"{strength['seasonal_strength']:.4f}"
    )

    print(
    f"Jacina trenda: "
    f"{strength['trend_strength']:.4f}"
    )
    print("\nPOREDJENJE SEZONALNOSTI ARTIKALA:")

    for code, name in PRODUCTS.items():

        data = daily[
        daily["product_code"] == code
        ].copy()

        train, validation, test = split_time_series(data)

        result = decompose_series(train)

        strength = calculate_strength(result)

        print(f"\n{name}")

        print(
        f"Sezonalnost: "
        f"{strength['seasonal_strength']:.4f}"
        )

        print(
        f"Trend: "
        f"{strength['trend_strength']:.4f}"
        )

        plot_stl(result).show()

        #autocorelation
        acf_result = calculate_acf(train)

        print("\nACF ANALIZA:")

        print(
        acf_result[
        acf_result["lag"].isin([1, 7, 14, 21, 28, 35, 42])
        ].round(4).to_string(index=False)
        )

        plot_acf(acf_result).show()

        print("\nPOREDJENJE AUTOKORELACIJA:")

    for code, name in PRODUCTS.items():

        data = daily[
        daily["product_code"] == code
        ].copy()

        train, validation, test = split_time_series(data)

        result = calculate_acf(train)

        print(f"\n{name}")

        print(
        result[
            result["lag"].isin([1, 7, 14, 21, 28, 35, 42])
        ].round(4).to_string(index=False)
        )

        pacf_result = calculate_pacf(train)

        print("\nPACF ANALIZA:")

        print(
        pacf_result
        .iloc[1:15]
        .round(4)
        .to_string(index=False)
    )

    plot_pacf(pacf_result).show()

    print("\nPOREDJENJE PARCIJALNIH AUTOKORELACIJA:")

    for code, name in PRODUCTS.items():

        data = daily[
        daily["product_code"] == code
        ].copy()

        train, validation, test = split_time_series(data)

        result = calculate_pacf(train)

        print(f"\n{name}")

        print(
        result
        .iloc[1:15]
        .round(4)
        .to_string(index=False)
        )
        print("\nADF TEST STACIONARNOSTI:")

    for code, name in PRODUCTS.items():

        data = daily[
        daily["product_code"] == code
        ].copy()

        train, validation, test = split_time_series(data)

        result = calculate_adf(train)

        print(f"\n{name}")

        print(f"ADF statistika: {result['statistic']:.4f}")
        print(f"P-vrijednost: {result['p_value']:.8f}")
        print(f"Broj pomaka: {result['lags']}")
        print(f"Broj opservacija: {result['observations']}")

        print("Kriticne vrijednosti:")
        print(f"  1%:  {result['critical_1']:.4f}")
        print(f"  5%:  {result['critical_5']:.4f}")
        print(f"  10%: {result['critical_10']:.4f}")

        if result["reject_unit_root"]:
            print("Zakljucak: Odbacujemo nultu hipotezu.")
            print("Nema dokaza za potrebu obicnog diferenciranja na osnovu ADF testa.")
        else:
            print("Zakljucak: Ne odbacujemo nultu hipotezu.")
            print("Potrebno je razmotriti diferenciranje.")

        
    print("\nWALK FORWARD VALIDACIJA MODELA:")

    all_metrics = []

    for code, name in PRODUCTS.items():

        data = daily[
        daily["product_code"] == code
        ].copy()

        train, validation, test = split_time_series(data)

        train_series = (
        train
        .sort_values("date")
        .set_index("date")["quantity"]
        .asfreq("D")
        )

        validation_series = (
        validation
        .sort_values("date")
        .set_index("date")["quantity"]
        .asfreq("D")
        )

        for model_name, forecast_function in models.items():

            results, metrics = walk_forward_validation(
            train_series,
            validation_series,
            forecast_function
            )

            print(f"\n{name} - {model_name}")

            print(results.head(7))

            print(f"Broj prognoziranih dana: {len(results)}")
            print(f"MAE: {metrics['MAE']:.4f}")
            print(f"RMSE: {metrics['RMSE']:.4f}")

            all_metrics.append({
            "product": name,
            "model": model_name,
            **metrics
            })

            plot_forecast_comparison(
            results,
            name,
            model_name
            ).show()

    metrics_df = pd.DataFrame(all_metrics)

    print("\nPOREDJENJE REZULTATA:")
    print(metrics_df.to_string(index=False))
if __name__ == "__main__":
    main()