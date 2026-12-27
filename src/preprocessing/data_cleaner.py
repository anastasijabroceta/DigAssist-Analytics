import pandas as pd
import numpy as np

from config import RECEIPT_TYPE, MOVEMENT_COLUMNS


def clean_receipts(df):

    # 1. Izdvajanje potrebnih kolona
    receipts = df[
        ["Broj", "Datum", "D.Šifra", "Iznos"]
    ].copy()

    # 2. Preimenovanje kolona
    receipts = receipts.rename(columns={
        "Broj": "number",
        "Datum": "date",
        "D.Šifra": "type",
        "Iznos": "amount"
    })

    # 3. Konverzija numerickih vrijednosti
    for column in ["number", "type", "amount"]:
        receipts[column] = pd.to_numeric(
            receipts[column],
            errors="coerce"
        )

    # 4. Filtriranje maloprodajnih racuna
    receipts = receipts[
        receipts["type"] == RECEIPT_TYPE
    ].copy()

    # 5. Konverzija datuma
    receipts["date"] = pd.to_datetime(
        receipts["date"],
        errors="coerce"
    ).dt.normalize()#zaokruzuje na ponoc

    # 6. Provjera nedostajucih vrijednosti
    if receipts[["number", "date", "amount"]].isna().any().any():
        raise ValueError(
            "Postoje racuni sa neispravnim podacima."
        )

    # 7. Izdvajanje godine
    receipts["year"] = receipts["date"].dt.year

    # 8. Provjera jedinstvenosti kljuca
    if receipts.duplicated(["year", "number"]).any():
        raise ValueError(
            "Postoje duplikati brojeva racuna unutar iste godine."
        )

    if receipts.empty:
        raise ValueError("Nema maloprodajnih racuna.")

    return receipts


def clean_movements(df):

    # 1. Izdvajanje potrebnih kolona
    movements = df[MOVEMENT_COLUMNS].copy()

    # 2. Konverzija datuma
    movements["day"] = pd.to_datetime(
        movements["datprom"],
        format="mixed",
        errors="coerce"
    ).dt.normalize()

    movements["year"] = movements["day"].dt.year

    # 3. Konverzija numerickih atributa
    for column in [
        "nalogsifra",
        "nalog_id",
        "roba_id",
        "kolicina",
        "iznos"
    ]:
        movements[column] = pd.to_numeric(
            movements[column],
            errors="coerce"
        )

    # 4. Provjera identifikatora stavki
    if movements["id"].isna().any():
        raise ValueError("Postoje stavke bez ID-a.")

    if movements["id"].duplicated().any():
        raise ValueError("Postoje duplirani ID-evi stavki.")

    # 5. Uklanjanje stavki bez kljuca
    movements = movements.dropna(
        subset=["year", "nalogsifra", "nalog_id"]
    ).copy()

    # 6. Oznacavanje neispravnih stavki
    movements["invalid"] = movements[
        ["iznos", "kolicina", "roba_id"]
    ].isna().any(axis=1)#horizontalno proveravamo u redovima da li ima Nan

    movements["invalid"] |= (
        ~np.isfinite(movements["iznos"]) |
        ~np.isfinite(movements["kolicina"])
    )

    return movements
