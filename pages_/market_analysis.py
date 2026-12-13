"""Market analysis: price, brands, cities, drivers, correlations."""
import plotly.express as px
import streamlit as st

from components import animations, charts, styles
from utils.helpers import fmt_inr

NUMC = ["resale_price", "registered_year", "engine_capacity", "kms_driven", "max_power", "seats", "mileage"]


def render(df, bundle) -> None:
    animations.page_header("Market Analysis", "What drives the price of a used car?", "📈", "#ff2e93")
    t1, t2, t3, t4 = st.tabs(["💰 Price & Time", "🏷️ Brands & Cities", "⚙️ Car Features", "🔗 Correlations"])

    with t1:
        c1, c2 = st.columns(2)
        with c1:
            by = df.groupby("registered_year")["resale_price"].median().reset_index()
            fig = px.area(by, x="registered_year", y="resale_price", markers=True)
            fig.update_layout(xaxis_title="Registered year", yaxis_title="Median price (₹)")
            charts.show(charts.style(fig, "Median price by registration year"), "ma_year")
        with c2:
            fig = px.histogram(df, x="resale_price", nbins=60, log_y=True, color_discrete_sequence=["#ff2e93"])
            fig.update_layout(xaxis_title="Price (₹)", yaxis_title="Listings (log)")
            charts.show(charts.style(fig, "Price distribution (log count)"), "ma_hist")
        c3, c4 = st.columns(2)
        with c3:
            fig = px.box(df, x="fuel_type", y="resale_price", color="fuel_type", log_y=True)
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Price (₹, log)")
            charts.show(charts.style(fig, "Price by fuel type"), "ma_fuel")
        with c4:
            order = df.groupby("body_type")["resale_price"].median().sort_values().index
            fig = px.box(df, x="body_type", y="resale_price", color="body_type", log_y=True, category_orders={"body_type": list(order)})
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Price (₹, log)")
            charts.show(charts.style(fig, "Price by body type"), "ma_body")

    with t2:
        c1, c2 = st.columns(2)
        with c1:
            top = df["brand"].value_counts().head(15).sort_values()
            fig = px.bar(x=top.values, y=top.index, orientation="h", color=top.values, color_continuous_scale=charts.SCALE)
            fig.update_layout(coloraxis_showscale=False, xaxis_title="Listings", yaxis_title="")
            charts.show(charts.style(fig, "Top 15 brands by listings", 480), "ma_brand_n")
        with c2:
            g = df.groupby("brand")["resale_price"].agg(["median", "count"])
            g = g[g["count"] >= 20].sort_values("median").tail(15)
            fig = px.bar(x=g["median"], y=g.index, orientation="h", color=g["median"], color_continuous_scale=charts.SCALE)
            fig.update_layout(coloraxis_showscale=False, xaxis_title="Median price (₹)", yaxis_title="")
            charts.show(charts.style(fig, "Most expensive brands (20+ listings)", 480), "ma_brand_p")
        cg = df.groupby("city")["resale_price"].agg(["median", "count"]).reset_index()
        fig = px.treemap(cg, path=["city"], values="count", color="median", color_continuous_scale=charts.SCALE)
        fig.update_traces(hovertemplate="%{label}<br>Listings: %{value}<br>Median: ₹%{color:,.0f}<extra></extra>")
        charts.show(charts.style(fig, "Cities: size = listings, colour = median price", 420), "ma_city")

    with t3:
        c1, c2 = st.columns(2)
        with c1:
            g = df.groupby("transmission_type")["resale_price"].median().reset_index()
            fig = px.bar(g, x="transmission_type", y="resale_price", color="transmission_type", text=g["resale_price"].map(fmt_inr))
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Median price (₹)")
            charts.show(charts.style(fig, "Transmission impact"), "ma_trans")
        with c2:
            g = df.groupby("owner_type")["resale_price"].median().reset_index()
            fig = px.bar(g, x="owner_type", y="resale_price", color="owner_type", text=g["resale_price"].map(fmt_inr))
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Median price (₹)")
            charts.show(charts.style(fig, "Owner type impact"), "ma_owner")
        s = df.dropna(subset=["kms_driven"]).sample(min(3000, len(df)), random_state=1)
        fig = px.scatter(s, x="kms_driven", y="resale_price", color="fuel_type", log_y=True, opacity=.6,
                         hover_data=["full_name", "city"])
        fig.update_layout(xaxis_title="Kilometres driven", yaxis_title="Price (₹, log)")
        charts.show(charts.style(fig, "Kilometres vs price (sample of 3,000)", 440), "ma_kms")

    with t4:
        corr = df[NUMC].corr(numeric_only=True)
        fig = px.imshow(corr, text_auto=".2f", color_continuous_scale="Tealrose", zmin=-1, zmax=1, aspect="auto")
        charts.show(charts.style(fig, "Correlation of numeric features", 520), "ma_corr")
        styles.note("Engine power (<b>max_power</b>) is the strongest linear signal for price, followed by registration year. "
                    "Older and more-driven cars are cheaper.")
