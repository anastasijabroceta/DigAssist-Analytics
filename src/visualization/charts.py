import plotly.express as px
import plotly.graph_objects as go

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