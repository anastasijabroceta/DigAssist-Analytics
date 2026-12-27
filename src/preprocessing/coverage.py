
import pandas as pd


def calculate_daily_coverage(receipts, verified):

    # Ukupan broj racuna po danima
    total = receipts.groupby("date").size()
    total = total.rename("receipts")

    # Broj potvrdjenih racuna po danima
    confirmed = verified.groupby("date").size()
    confirmed = confirmed.rename("matched")

    # Spajanje rezultata
    coverage = pd.concat(
        [total, confirmed],
        axis=1
    ).fillna(0)

    # Broj racuna koji nedostaju
    coverage["missing"] = (
        coverage["receipts"] - coverage["matched"]
    )

    # Pokrivenost
    coverage["coverage"] = (
        coverage["matched"] / coverage["receipts"]
    )

    return coverage.reset_index().sort_values("date")

def find_missing_days(coverage, start_date, end_date):

    all_days = pd.date_range(
        start=start_date,
        end=end_date,
        freq="D"
    )

    recorded_days = pd.DatetimeIndex(
        coverage["date"]
    )

    missing_days = all_days.difference(#difference() pronalazi datume koji postoje u prvom skupu, ali ne postoje u drugom
        recorded_days
    )

    return missing_days