"""Cinematic landing page."""
import streamlit as st

from components import animations, styles
from utils.helpers import fmt_inr


def _go(page: str) -> None:
    st.session_state["nav"] = page


def render(df, bundle) -> None:
    stats = {"n": int(len(df)), "brands": int(df["brand"].nunique()), "cities": int(df["city"].nunique()),
             "r2": round(bundle["r2"], 3), "acc": round(float(bundle["clf_res"]["test_acc"].max()) * 100, 1)}
    animations.landing(stats)

    c1, c2, c3 = st.columns([1, 1, 1])
    c1.button("🚀 Launch Dashboard", on_click=_go, args=("Overview",), key="go_overview", type="primary")
    c2.button("📈 Explore the Market", on_click=_go, args=("Market Analysis",), key="go_market")
    c3.button("🤖 Predict a Price", on_click=_go, args=("AI Price Predictor",), key="go_predict")

    styles.section("What's inside", "✨")
    st.markdown(f"""
    <div class="fcards">
     <div class="fcard" style="animation-delay:.1s"><div class="ic">📊</div><h4>Live Analytics</h4>
       <p>KPI cards and interactive charts on price, age, fuel, brands and cities across {len(df):,} real listings.</p></div>
     <div class="fcard" style="animation-delay:.25s"><div class="ic">🧠</div><h4>ML Models</h4>
       <p>Random Forest, Linear Regression, SVM, kNN and Decision Trees, compared side by side.</p></div>
     <div class="fcard" style="animation-delay:.4s"><div class="ic">🤖</div><h4>AI Price Engine</h4>
       <p>Describe any car and get an instant resale estimate, a price class and similar listings.
       Median market price: {fmt_inr(df['resale_price'].median())}.</p></div>
    </div>""", unsafe_allow_html=True)

    styles.section("How it works", "🛣️")
    st.markdown("""
    <div class="steps">
     <div class="step"><div class="n">1</div><b>Raw data</b><span>Prices, specs, cities</span></div>
     <div class="step" style="animation-delay:.15s"><div class="n">2</div><b>Cleaning</b><span>Units, outliers, body types</span></div>
     <div class="step" style="animation-delay:.3s"><div class="n">3</div><b>Modelling</b><span>Pipelines and cross-checks</span></div>
     <div class="step" style="animation-delay:.45s"><div class="n">4</div><b>Prediction</b><span>Instant resale estimate</span></div>
    </div>""", unsafe_allow_html=True)
    st.caption("Built with Streamlit, scikit-learn and Plotly. Data: used-car listings from the Indian market.")
