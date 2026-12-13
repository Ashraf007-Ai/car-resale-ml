"""Brand explorer with live filters."""
import plotly.express as px
import streamlit as st

from components import animations, charts, kpi_cards, styles
from utils.helpers import fmt_inr


def render(df, bundle) -> None:
    animations.page_header("Brand Explorer", "Filter the market and compare brands", "🏷️", "#ffb800")
    brands_all = df["brand"].value_counts().index.tolist()
    default = [b for b in ["Maruti", "Hyundai", "Honda"] if b in brands_all]
    with st.expander("🎛️ Filters", expanded=True):
        c1, c2, c3 = st.columns(3)
        brands = c1.multiselect("Brands (empty = all)", brands_all, default=default, key="be_brands")
        cities = c2.multiselect("Cities (empty = all)", sorted(df["city"].dropna().unique()), key="be_cities")
        fuels = c3.multiselect("Fuel (empty = all)", sorted(df["fuel_type"].dropna().unique()), key="be_fuels")
        y0, y1 = int(df["registered_year"].min()), int(df["registered_year"].max())
        c4, c5 = st.columns(2)
        yr = c4.slider("Registered year", y0, y1, (y0, y1), key="be_year")
        pmax = float(df["resale_price"].max()) / 1e5
        pr = c5.slider("Price (₹ Lakh)", 0.0, round(pmax, 1), (0.0, round(pmax, 1)), key="be_price")

    f = df
    if brands: f = f[f["brand"].isin(brands)]
    if cities: f = f[f["city"].isin(cities)]
    if fuels: f = f[f["fuel_type"].isin(fuels)]
    f = f[f["registered_year"].between(*yr) & f["resale_price"].between(pr[0] * 1e5, pr[1] * 1e5)]
    if f.empty:
        charts.empty()
        return

    kpi_cards.render([
        ("🚗", "Cars", f"{len(f):,}", f"{f['model_family'].nunique()} model families"),
        ("💰", "Median price", fmt_inr(f["resale_price"].median()), f"Max {fmt_inr(f['resale_price'].max())}"),
        ("🛣️", "Median kms", f"{f['kms_driven'].median():,.0f}", "kilometres"),
        ("📅", "Median year", f"{f['registered_year'].median():.0f}", "registration"),
    ])
    styles.section("Depreciation curves", "📉")
    top = f["brand"].value_counts().head(6).index
    d = f[f["brand"].isin(top)].groupby(["brand", "registered_year"])["resale_price"].median().reset_index()
    fig = px.line(d, x="registered_year", y="resale_price", color="brand", markers=True)
    fig.update_layout(xaxis_title="Registered year", yaxis_title="Median price (₹)")
    charts.show(charts.style(fig, "Median price by year (up to 6 brands)", 430), "be_dep")

    c1, c2 = st.columns(2)
    with c1:
        fig = px.histogram(f, x="resale_price", nbins=40, color_discrete_sequence=["#00e5ff"])
        fig.update_layout(xaxis_title="Price (₹)", yaxis_title="Listings")
        charts.show(charts.style(fig, "Price distribution"), "be_hist")
    with c2:
        s = f.dropna(subset=["kms_driven"]).sample(min(2000, len(f)), random_state=2)
        fig = px.scatter(s, x="kms_driven", y="resale_price", color="brand", opacity=.65, hover_data=["full_name"])
        fig.update_layout(xaxis_title="Kilometres driven", yaxis_title="Price (₹)")
        charts.show(charts.style(fig, "Kilometres vs price"), "be_sc")

    styles.section("Top models", "🏁")
    m = (f.groupby("model_family").agg(Listings=("resale_price", "size"), Median_Price=("resale_price", "median"),
                                      Avg_Kms=("kms_driven", "mean")).sort_values("Listings", ascending=False).head(15).reset_index())
    m["Median_Price"] = m["Median_Price"].map(fmt_inr)
    m["Avg_Kms"] = m["Avg_Kms"].round(0).map(lambda v: f"{v:,.0f}" if v == v else "—")
    charts.table(m.rename(columns={"model_family": "Model", "Median_Price": "Median price", "Avg_Kms": "Avg kms"}))
