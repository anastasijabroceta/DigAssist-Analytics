import numpy as np


def calculate_mae(actual, forecast):

    actual = np.asarray(actual, dtype=float)
    forecast = np.asarray(forecast, dtype=float)

    return np.mean(np.abs(actual - forecast))


def calculate_rmse(actual, forecast):

    actual = np.asarray(actual, dtype=float)
    forecast = np.asarray(forecast, dtype=float)

    return np.sqrt(np.mean((actual - forecast) ** 2))


def calculate_metrics(actual, forecast):

    return {
        "MAE": calculate_mae(actual, forecast),
        "RMSE": calculate_rmse(actual, forecast)
    }