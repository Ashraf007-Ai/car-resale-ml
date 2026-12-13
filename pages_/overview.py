"""Overview: KPI cards, data quality, searchable dataset."""
import pandas as pd
import plotly.express as px
import streamlit as st

from components import animations, charts, kpi_cards, styles
from utils.data_loader import dataset_info
from utils.helpers import REF_YEAR, fmt_inr


def render(df, bundle) -> None:
    animations.page_header("Market Overview", "The used-car market at a glance", "📊", "#00e5ff")
    age = REF_YEAR - df["registered_year"]
    kpi_cards.render([
        ("🚗", "Listings", f"{len(df):,}", f"{df['brand'].nunique()} brands"),
        ("💰", "Median price", fmt_inr(df["resale_price"].median()), f"Mean {fmt_inr(df['resale_price'].mean())}"),
        ("🛣️", "Avg kms driven", f"{df['kms_driven'].mean():,.0f}", "kilometres"),
        ("📅", "Avg car age", f"{age.mean():.1f} yrs", f"Registered {int(df['registered_year'].min())}-{int(df['registered_year'].max())}"),
        ("🏆", "Top brand", str(df["brand"].mode()[0]), f"{(df['brand'] == df['brand'].mode()[0]).mean():.0%} of listings"),
        ("🏙️", "Most active city", str(df["city"].mode()[0]), f"{df['city'].nunique()} cities"),
        ("⚙️", "Automatic", f"{(df['transmission_type'] == 'Automatic').mean():.0%}", "of listings"),
        ("⛽", "Petrol", f"{(df['fuel_type'] == 'Petrol').mean():.0%}", f"Diesel {(df['fuel_type'] == 'Diesel').mean():.0%}"),
    ])

    styles.section("Data quality", "🧪")
    info = dataset_info()
    c1, c2 = st.columns([1, 1.2])
    with c1:
        st.markdown(f'<div class="note"><b>{info["raw_rows"]:,}</b> raw rows, <b>{info["duplicates"]:,}</b> duplicates removed, '
                    f'<b>{len(df):,}</b> clean rows. Missing values are imputed inside the model pipelines '
                    f'(median for numbers, most frequent for categories).</div>', unsafe_allow_html=True)
        st.write("")
        pc = df["price_class"].value_counts().reindex(["low", "medium", "large"]).fillna(0)
        fig = px.pie(values=pc.values, names=pc.index, hole=.6, color=pc.index,
                     color_discrete_map={"low": "#00e676", "medium": "#ffb800", "large": "#ff2e93"})
        charts.show(charts.style(fig, "Price classes (equal thirds of the training set)", 320), "ov_pc")
    with c2:
        miss = df[["registered_year", "engine_capacity", "insurance", "kms_driven", "owner_type", "max_power",
                   "seats", "mileage"]].isna().sum().sort_values()
        miss = miss[miss > 0]
        if len(miss):
            fig = px.bar(x=miss.values, y=miss.index, orientation="h", color=miss.values, color_continuous_scale=charts.SCALE)
            fig.update_layout(coloraxis_showscale=False, xaxis_title="Missing values", yaxis_title="")
            charts.show(charts.style(fig, "Missing values after cleaning", 400), "ov_miss")
        else:
            charts.empty("No missing values.")

    styles.section("Browse the data", "🔎")
    q = st.text_input("Search by car name", placeholder="e.g. Hyundai Creta", key="ov_search")
    view = df[df["full_name"].str.contains(q, case=False, na=False, regex=False)] if q else df
    if view.empty:
        charts.empty("No cars match your search.")
    else:
        cols = ["full_name", "resale_price", "registered_year", "kms_driven", "fuel_type", "transmission_type",
                "owner_type", "body_type", "city"]
        charts.table(view[cols].head(500).rename(columns=lambda c: c.replace("_", " ").title()))
        st.caption(f"Showing {min(len(view), 500):,} of {len(view):,} matching cars.")
