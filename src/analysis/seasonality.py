from statsmodels.tsa.seasonal import STL

from config import SEASONAL_PERIOD


def decompose_series(product_data):

    series = (
        product_data
        .sort_values("date")
        .set_index("date")["quantity"] #Datum postavljam kao indeks, a količinu izdvajamo kao vremensku seriju
        .asfreq("D")
    )

    model = STL(
        series,
        period=SEASONAL_PERIOD,
        robust=True #Smanjuje uticaj ekstremnih vrijednosti na procjenu komponenti
    )

    result = model.fit()

    return result

def calculate_strength(result):

    trend = result.trend
    seasonal = result.seasonal
    residual = result.resid

    residual_variance = residual.var()

    seasonal_variance = (seasonal + residual).var()

    trend_variance = (trend + residual).var()

    seasonal_strength = (
        max(0, 1 - residual_variance / seasonal_variance)
        if seasonal_variance > 0 else 0
    )

    trend_strength = (
        max(0, 1 - residual_variance / trend_variance)
        if trend_variance > 0 else 0
    )

    return {
        "seasonal_strength": seasonal_strength,
        "trend_strength": trend_strength
    }