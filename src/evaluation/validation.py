import pandas as pd

from config import FORECAST_HORIZON
from src.evaluation.metrics import calculate_metrics


def walk_forward_validation(
    train,
    evaluation,
    forecast_function,#Parametar forecast_function predstavlja funkciju koja generiše prognozu
    horizon=FORECAST_HORIZON
):

    if horizon <= 0:
        raise ValueError("Horizont mora biti pozitivan!")

    history = train.copy()

    results = []

    for start in range(
        0, len(evaluation) - horizon + 1, horizon#osigurava da evaluiramo samo kompletne sedmodnevne periode
    ):

        actual = evaluation.iloc[start:start + horizon]#ove vrednosti predstavljaju stvarne prodajne podatke za trenutni horizont ne prosledjujemo ih 

        forecast = forecast_function(
            history,
            horizon=horizon
        )

        if not forecast.index.equals(actual.index):
            raise ValueError("Datumi prognoze i prodaje se ne poklapaju!")

        if actual.isna().any() or forecast.isna().any():
            raise ValueError("Nedostaju vrijednosti!")

        comparison = pd.DataFrame({
            "actual": actual,
            "forecast": forecast
        })

        results.append(comparison)

        history = pd.concat([history, actual])#Nakon posljednje iteracije istorija sadrži kompletan trening i validacioni skup

    if not results:
        raise ValueError("Nema dovoljno podataka za evaluaciju!")

    results = pd.concat(results)

    metrics = calculate_metrics(
        results["actual"],
        results["forecast"]
    )

    return results, metrics