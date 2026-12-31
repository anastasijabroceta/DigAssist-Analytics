import numpy as np
import pandas as pd

from config import SEASONAL_PERIOD, FORECAST_HORIZON


def seasonal_naive_forecast(
    series,
    horizon=FORECAST_HORIZON,
    period=SEASONAL_PERIOD
):

    if period <= 0 or horizon <= 0:
        raise ValueError("Period i horizont moraju biti pozitivni!")

    if len(series) < period:
        raise ValueError("Nedovoljno podataka za Seasonal Naive!")

    last_season = series.iloc[-period:].to_numpy()

    predictions = []

    for i in range(horizon):
        prediction = last_season[i % period]
        predictions.append(prediction)

    future_dates = pd.date_range(
        start=series.index[-1] + pd.Timedelta(days=1),
        periods=horizon,
        freq="D"
    )

    return pd.Series(
        np.maximum(predictions, 0),#Svaku negativnu prognozu zamjenjujemo nulom
        index=future_dates,
        name="forecast"
    )