def calculate_statistics(daily):

    statistics = daily.groupby(
        "product_name"
    )["quantity"].agg(
        count="count",
        total="sum",
        mean="mean",
        median="median",
        minimum="min",
        maximum="max",
        variance="var",
        std="std",
        q1=lambda x: x.quantile(0.25),
        q3=lambda x: x.quantile(0.75)
    )

    statistics["cv"] = (
        statistics["std"] /
        statistics["mean"] * 100
    )

    return statistics
#Dok smo u prethodnoj tabeli posmatrali svih 702 dana zajedno, sada posmatramo sve ponedjeljke zajedno, sve utorke zajedno itd
def calculate_weekday_statistics(daily):

    data = daily.copy()

    data["weekday"] = data["date"].dt.dayofweek

    statistics = data.groupby(
        ["product_name", "weekday"]
    )["quantity"].agg(
        mean="mean",
        median="median",
        std="std",
        count="count"
    ).reset_index()

    return statistics