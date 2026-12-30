import pandas as pd

from statsmodels.tsa.stattools import acf, pacf

from config import ACF_LAGS, PACF_LAGS


def calculate_acf(product_data):

    series = (
        product_data
        .sort_values("date")
        .set_index("date")["quantity"]
        .asfreq("D")
    )

    values, confidence = acf(
        series,
        nlags=ACF_LAGS,
        alpha=0.05,
        fft=True,#Koristi brzu Fourierovu transformaciju za efikasnije računanje
        result_object=False
    )#values-Niz od 43 koeficijenta autokorelacije
    #Matrica dimenzija 43 × 2, koja sadrži donju i gornju granicu intervala pouzdanosti za svaki lag

    result = pd.DataFrame({
        "lag": range(len(values)),
        "acf": values,
        "lower": confidence[:, 0] - values, #Izdvaja prvu kolonu, odnosno donje granice
        "upper": confidence[:, 1] - values
    })

    return result
def calculate_pacf(product_data):

    series = (
        product_data
        .sort_values("date")
        .set_index("date")["quantity"]
        .asfreq("D")
    )

    values, confidence = pacf(
        series,
        nlags=PACF_LAGS,#Maksimalni vremenski pomak
        alpha=0.05,
        method="ywm"#Yule–Walker metoda bez korekcije imenitelja autokovarijanse
    )

    result = pd.DataFrame({
        "lag": range(len(values)),
        "pacf": values,
        "lower": confidence[:, 0] - values,
        "upper": confidence[:, 1] - values
    })

    return result
