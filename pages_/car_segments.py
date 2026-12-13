"""K-Means car segments (unsupervised), mirroring the notebook's K-Means section."""
import plotly.express as px
import streamlit as st

from components import animations, charts, kpi_cards, styles
from utils import clustering
from utils.helpers import fmt_inr

ICON = {"Older & compact": "🚙", "Newer, low kms": "🆕", "Big & powerful": "🏋️"}


def render(df, bundle) -> None:
    animations.page_header("Car Segments", "K-Means groups the cars without ever seeing the price", "🧩", "#e040fb")
    with st.spinner("Clustering the market..."):
        clu = clustering.compute(df, len(df))
    prof, chk = clu["profile"].sort_values("resale_price"), clu["check"].set_index("k")

    kpi_cards.render([
        (ICON.get(r["segment"], "🚗"), r["segment"], f"{int(r['cars']):,} cars",
         f"Median {fmt_inr(r['resale_price'])}, {int(r['registered_year'])}, {r['max_power']:.0f} bhp")
        for _, r in prof.iterrows()])

    styles.section("Choosing k", "📐")
    el = clu["elbow"]
    c1, c2 = st.columns(2)
    with c1:
        fig = px.line(el, x="k", y="inertia", markers=True)
        fig.update_layout(xaxis_title="k (number of clusters)", yaxis_title="Inertia")
        charts.show(charts.style(fig, "Elbow method", 340), "cs_elbow")
    with c2:
        fig = px.line(el, x="k", y="silhouette", markers=True)
        fig.update_layout(xaxis_title="k (number of clusters)", yaxis_title="Silhouette score")
        charts.show(charts.style(fig, "Silhouette score", 340), "cs_sil")
    styles.note("The notebook uses <b>k = 3</b>. Silhouette is highest for k = 2, but k = 3 matches the three price classes best "
                f"(ARI {chk.loc[3, 'ari']:.2f}, NMI {chk.loc[3, 'nmi']:.2f}) and explains "
                f"{chk.loc[3, 'price_var_explained']:.0%} of the log-price variation.")

    styles.section("The 3 segments", "🗺️")
    c1, c2 = st.columns([1.3, 1])
    with c1:
        fig = px.scatter(clu["pca"], x="pca1", y="pca2", color="segment", opacity=.55)
        fig.update_traces(marker=dict(size=5))
        fig.update_layout(xaxis_title="PCA 1", yaxis_title="PCA 2", legend_title="")
        charts.show(charts.style(fig, "Segments in 2D (PCA)", 420), "cs_pca")
    with c2:
        ct = clu["crosstab"].reset_index(names="segment").melt(id_vars="segment", var_name="price class", value_name="share")
        fig = px.bar(ct, x="segment", y="share", color="price class", barmode="stack",
                     color_discrete_map={"low": "#00e676", "medium": "#ffb800", "large": "#ff2e93"},
                     category_orders={"price class": ["low", "medium", "large"]})
        fig.update_layout(xaxis_title="", yaxis_title="Share of cars", yaxis_tickformat=".0%")
        charts.show(charts.style(fig, "Price classes inside each segment", 420), "cs_cross")

    t = prof.reset_index(drop=True).rename(columns={
        "segment": "Segment", "registered_year": "Year", "engine_capacity": "Engine (cc)", "kms_driven": "Kms",
        "max_power": "Power (bhp)", "seats": "Seats", "mileage": "Mileage", "resale_price": "Median price", "cars": "Cars"})
    t["Median price"] = t["Median price"].map(fmt_inr)
    charts.table(t)

    styles.section("How well do the clusters match the price?", "🔬")
    show = chk.reset_index().rename(columns={"silhouette": "Silhouette", "ari": "ARI", "nmi": "NMI",
                                             "price_var_explained": "Price variance explained"}).round(3)
    charts.table(show)
    styles.note("The price is used only to <i>check</i> the clusters, never to build them. K-Means groups cars by year, kilometres, "
                "engine and power, so the groups follow the price but are not the same as the price classes.")

    styles.section("Can K-Means help the prediction models?", "🧪")
    charts.table(clustering.NOTEBOOK_KM_HELP.rename(columns={
        "version": "Version", "linear_log_cv_r2": "Linear (log) CV R²", "svm_cv_f1": "SVM CV macro F1"}))
    styles.note("From the notebook (5-fold CV on the training data): adding the distances to the cluster centres does <b>not</b> help "
                "in a clear way, because the models already use the same columns. So K-Means is used here to <b>understand</b> the "
                "types of cars, not to improve the prediction.")
