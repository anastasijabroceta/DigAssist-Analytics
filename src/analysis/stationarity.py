from statsmodels.tsa.stattools import adfuller

from config import SIGNIFICANCE_LEVEL


def calculate_adf(product_data):

    series = (
        product_data
        .sort_values("date")
        .set_index("date")["quantity"]
        .asfreq("D")
    )
    statistic, p_value, lags, observations, critical, aic = adfuller(
        series,
        regression="c",#Određuje oblik regresione jednačine koju koristi ADF test,c sa konstantom, to cu za pocetak jer vr serije imaju nenulti nivo prodaje
        autolag="aic",
        result_object=False
    )
    #AIC uspostavlja ravnotežu između kvaliteta prilagođavanja podacima i složenosti modela. Manja vrijednost AIC-a je poželjnija među uporedivim modelima.
            #Omogućava biblioteci da automatski izabere broj pomaka na osnovu Akaike informacionog kriterijuma
    

    
    return {
        "statistic": statistic,
        "p_value": p_value,
        "lags": lags,
        "observations": observations,
        "critical_1": critical["1%"],
        "critical_5": critical["5%"],
        "critical_10": critical["10%"],
        "aic": aic,
        "reject_unit_root": p_value < SIGNIFICANCE_LEVEL
    }