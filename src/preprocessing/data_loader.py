import pandas as pd

from config import MOVEMENTS_FILE, RECEIPTS_FILE
from config import DAILY_SALES_FILE


def load_movements():
    df = pd.read_csv(
        MOVEMENTS_FILE,
        sep=";",
        low_memory=False
    )

    return df


def load_receipts():
    df = pd.read_excel(
        RECEIPTS_FILE,
        engine="openpyxl"
    )

    return df
def load_daily_sales():

    return pd.read_csv(
        DAILY_SALES_FILE,
        parse_dates=["date"]
    )