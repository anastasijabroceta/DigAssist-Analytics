from config import (
    VALIDATION_RATIO,
    TEST_RATIO,
    FORECAST_HORIZON
)


def split_time_series(product_data):

    data = product_data.sort_values("date").reset_index(drop=True)

    n = len(data)

    validation_size = round(
        n * VALIDATION_RATIO / FORECAST_HORIZON) * FORECAST_HORIZON#(702*0.15/7)*7

    test_size = round(
        n * TEST_RATIO / FORECAST_HORIZON) * FORECAST_HORIZON

    train_size = n - validation_size - test_size

    train = data.iloc[:train_size].copy()

    validation = data.iloc[
        train_size:train_size + validation_size
    ].copy()

    test = data.iloc[
        train_size + validation_size:
    ].copy()

    return train, validation, test