import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def plot_time_series(product_data):

    data = product_data.sort_values("date").copy()

    data["rolling_mean"] = (
        data["quantity"].rolling(window=7).mean()
    )

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=data["date"],
        y=data["quantity"],
        mode="lines",
        name="Dnevna prodaja",
        line=dict(color="#2563A6", width=1) #plava-stvarna dnevna prodaja
    ))

    fig.add_trace(go.Scatter(
        x=data["date"],
        y=data["rolling_mean"],
        mode="lines",
        name="Sedmodnevni prosjek", #sedmodnevni pokretni prosjek.
        line=dict(color="#0D9488", width=2)
    ))

    fig.update_layout(
        title="Istorijska dnevna prodaja",
        xaxis_title="Datum",
        yaxis_title="Količina (kom)",
        template="plotly_white",
        hovermode="x unified", #Omogućava da prelaskom miša preko grafikona istovremeno vidimo datum, stvarnu prodaju i pokretni prosjek
        height=450
    )

    return fig

def plot_weekday_sales(weekday_statistics):

    data = weekday_statistics.sort_values("weekday").copy()

    days = {
        0: "Pon",
        1: "Uto",
        2: "Sri",
        3: "Čet",
        4: "Pet",
        5: "Sub",
        6: "Ned"
    }

    data["day_name"] = data["weekday"].map(days)

    colors = [
        "#0D9488" if day >= 5 else "#2563A6"
        for day in data["weekday"]
    ]

    fig = go.Figure(go.Bar(
        x=data["day_name"],
        y=data["mean"],
        marker_color=colors,
        text=data["mean"].round(2),
        textposition="outside"
    ))

    fig.update_layout(
        title="Prosječna prodaja po danima u sedmici",
        xaxis_title="Dan u sedmici",
        yaxis_title="Prosječna količina (kom)",
        template="plotly_white",
        height=400
    )

    return fig
def plot_histogram(product_data):

    quantity = product_data["quantity"]

    fig = px.histogram(
        product_data,
        x="quantity",
        nbins=25,
        color_discrete_sequence=["#2563A6"]
    )

    fig.add_vline(
        x=quantity.mean(),
        line_color="#0D9488",
        line_width=2,
        annotation_text="Prosjek"
    )

    fig.add_vline(
        x=quantity.median(),
        line_color="#EA580C",
        line_dash="dash",
        line_width=2,
        annotation_text="Medijana",
        annotation_position="top left"
    )

    fig.update_layout(
        title="Raspodjela dnevne prodaje",
        xaxis_title="Dnevna količina (kom)",
        yaxis_title="Broj dana",
        template="plotly_white",
        bargap=0.05,
        height=400
    )

    return fig
def plot_boxplot(product_data):

    fig = go.Figure()

    fig.add_trace(go.Box(
        x=product_data["quantity"],
        orientation="h",
        name="Dnevna prodaja",
        boxpoints="outliers",
        boxmean=True,
        marker_color="#2563A6"
    ))

    fig.update_layout(
        title="Raspodjela dnevne prodaje",
        xaxis_title="Količina (kom)",
        template="plotly_white",
        height=250,
        showlegend=False
    )

    return fig

def plot_stl(result):

    fig = make_subplots(
        rows=4,
        cols=1,
        shared_xaxes=True,#Zajednička vremenska osa
        vertical_spacing=0.06,
        subplot_titles=[
            "Originalna vremenska serija",
            "Trend",
            "Sezonska komponenta",
            "Reziduali"
        ]
    )

    components = [
        (result.observed, "#2563A6"),
        (result.trend, "#0D9488"),
        (result.seasonal, "#B88629"),
        (result.resid, "#64748B")
    ]

    for i, (component, color) in enumerate(
        components, start=1
    ):

        fig.add_trace(
            go.Scatter(
                x=component.index,
                y=component.values,
                mode="lines",
                line=dict(color=color, width=1.5)
            ),
            row=i,#Red u kojem se crta komponenta
            col=1
        )

    fig.update_layout(
        title="STL dekompozicija vremenske serije",
        template="plotly_white",
        height=800,
        showlegend=False
    )

    fig.update_xaxes(
        title_text="Datum",
        row=4,
        col=1
    )

    fig.update_yaxes(title_text="Količina", row=1, col=1)
    fig.update_yaxes(title_text="Trend", row=2, col=1)
    fig.update_yaxes(title_text="Efekat", row=3, col=1)
    fig.update_yaxes(title_text="Greška", row=4, col=1)

    return fig

def plot_correlation(result, column, title, y_title):

    fig = go.Figure()

    # Donja granica
    fig.add_trace(go.Scatter(
        x=result["lag"],
        y=result["lower"],
        mode="lines",
        line=dict(width=0),
        showlegend=False,
        hoverinfo="skip"
    ))

    # Gornja granica
    fig.add_trace(go.Scatter(
        x=result["lag"],
        y=result["upper"],
        mode="lines",
        line=dict(width=0),
        fill="tonexty",
        fillcolor="rgba(37, 99, 166, 0.15)",
        name="95% granice"
    ))

    colors = [
        "#D97706" if lag > 0 and lag % 7 == 0
        else "#2563A6"
        for lag in result["lag"]
    ]

    # Vertikalne linije
    for lag, value, color in zip(
        result["lag"],
        result[column],
        colors
    ):
        fig.add_shape(
            type="line",
            x0=lag,
            x1=lag,
            y0=0,
            y1=value,
            line=dict(color=color, width=2)
        )

    # Tacke
    fig.add_trace(go.Scatter(
        x=result["lag"],
        y=result[column],
        mode="markers",
        marker=dict(
            size=7,
            color=colors
        ),
        name=y_title
    ))

    fig.add_hline(
        y=0,
        line_color="gray"
    )

    fig.update_layout(
        title=title,
        xaxis_title="Lag (broj dana)",
        yaxis_title=y_title,
        template="plotly_white",
        height=450
    )

    fig.update_xaxes(dtick=7)
    fig.update_yaxes(range=[-1.05, 1.05])

    return fig

def plot_acf(result):

    return plot_correlation(
        result,
        column="acf",
        title="ACF - Autokorelacija vremenske serije",
        y_title="Autokorelacija"
    )


def plot_pacf(result):

    return plot_correlation(
        result,
        column="pacf",
        title="PACF - Parcijalna autokorelacija",
        y_title="Parcijalna autokorelacija"
    )
def plot_forecast_comparison(results, product_name, model_name):

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=results.index,
        y=results["actual"],
        mode="lines",
        name="Stvarna prodaja",
        line=dict(color="#2563eb")
    ))

    fig.add_trace(go.Scatter(
        x=results.index,
        y=results["forecast"],
        mode="lines",
        name="Prognozirana prodaja",
        line=dict(color="#f97316", dash="dash")
    ))

    fig.update_layout(
        title=f"{product_name} - {model_name}",
        xaxis_title="Datum",
        yaxis_title="Kolicina (kom)",
        hovermode="x unified",
        template="plotly_white"
    )

    return fig