"""AutoVista - Car Resale Price Intelligence. Run with:  streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="AutoVista | Car Resale Intelligence", page_icon="🏎️", layout="wide",
                   initial_sidebar_state="expanded")

from components import animations, styles  # noqa: E402
from pages_ import (brand_explorer, car_segments, landing_page, market_analysis, model_performance, overview,  # noqa: E402
                    price_predictor)
from utils import model  # noqa: E402
from utils.data_loader import load_clean_data  # noqa: E402

PAGES = {
    "Home": landing_page, "Overview": overview, "Market Analysis": market_analysis,
    "Brand Explorer": brand_explorer, "Car Segments": car_segments, "Model Performance": model_performance, "AI Price Predictor": price_predictor,
}
ICONS = {"Home": "🏁", "Overview": "📊", "Market Analysis": "📈", "Brand Explorer": "🏷️",
         "Car Segments": "🧩", "Model Performance": "🧠", "AI Price Predictor": "🤖"}

styles.inject()
if st.session_state.get("nav") not in PAGES:
    st.session_state["nav"] = "Home"

with st.sidebar:
    st.markdown('<div class="brand">🏎️ AutoVista</div><div class="brand-sub">Car resale price intelligence</div>', unsafe_allow_html=True)
    st.radio("Navigate", list(PAGES), key="nav", format_func=lambda p: f"{ICONS[p]}  {p}", label_visibility="collapsed")
    st.markdown("---")
    st.caption("ML project: used-car resale price prediction")

try:
    df = load_clean_data()
except FileNotFoundError as exc:
    st.error(f"{exc} Put `car_resale_prices.csv` inside the `data/` folder and refresh.", icon="📂")
    st.stop()
except Exception as exc:
    st.error(f"Could not read the dataset ({type(exc).__name__}). Check that the CSV is the original file.", icon="⚠️")
    st.stop()

loader = st.empty()
if not model.bundle_exists():
    loader.markdown(animations.loader_html("Training the models for the first time (about a minute). This only happens once..."),
                    unsafe_allow_html=True)
try:
    bundle = model.get_bundle(df, len(df))
finally:
    loader.empty()

PAGES[st.session_state["nav"]].render(df, bundle)
