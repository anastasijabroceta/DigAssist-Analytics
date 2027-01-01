from statsmodels.tsa.holtwinters import ExponentialSmoothing

from config import SEASONAL_PERIOD, FORECAST_HORIZON


def holt_winters_forecast(
    series,
    horizon=FORECAST_HORIZON,
    period=SEASONAL_PERIOD
):

    model = ExponentialSmoothing(
        series.asfreq("D"), #Dnevna vremenska serija
        trend="add",
        seasonal="add",
        seasonal_periods=period,
        initialization_method="estimated"#Procjena početnih komponenti tokom prilagođavanja modela
    )

    fitted_model = model.fit(optimized=True)
    print("Alpha:", fitted_model.params["smoothing_level"])
    print("Beta:", fitted_model.params["smoothing_trend"])
    print("Gamma:", fitted_model.params["smoothing_seasonal"])
    print("SSE:", fitted_model.sse)

    forecast = fitted_model.forecast(horizon)#Na osnovu procijenjenog nivoa, trenda i sezonalnosti generišemo prognozu za narednih sedam dana.

    return forecast.clip(lower=0).rename("forecast")#Negativne prognoze ograničavamo na nulu, kao i kod Seasonal Naive modela