from pathlib import Path

# Putanje do direktorijuma
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Putanje do datoteka
MOVEMENTS_FILE = RAW_DATA_DIR / "robna_kretanja.csv"
RECEIPTS_FILE = RAW_DATA_DIR / "racuni.xlsx"

DAILY_SALES_FILE = PROCESSED_DATA_DIR / "dnevna_prodaja.csv"

# Artikli koje analiziramo
PRODUCTS = {
    9681: "Hljeb Milićević",
    620: "Tešanjski kiseljak 2 L",
    7092: "Mlijeko Mizo 2,8%"
}

# Period analize
START_DATE = "2024-01-30"
END_DATE = "2025-12-31"

# Parametri vremenske serije
SEASONAL_PERIOD = 7
FORECAST_HORIZON = 7

RECEIPT_TYPE = 2

MOVEMENT_COLUMNS = [
    "id",
    "datprom",
    "nalog_id",
    "nalogsifra",
    "roba_id",
    "robasifra",
    "robanaziv",
    "jedmeresifra",
    "kolicina",
    "iznos"
]

AMOUNT_TOLERANCE=0.02

CLOSED_DAYS = [
    "2024-05-05",#pravoslavni vaskrs te godine plus nedelja
    "2025-01-01",
    "2025-01-07"
]

TRAIN_RATIO = 0.70
VALIDATION_RATIO = 0.15
TEST_RATIO = 0.15

ACF_LAGS = 42#6 kompletnih sedmicnih ciklusa
PACF_LAGS = 42

SIGNIFICANCE_LEVEL = 0.05