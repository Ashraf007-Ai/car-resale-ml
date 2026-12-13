"""AI price prediction engine (last page)."""
import time

import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

from components import animations, charts, styles
from utils import clustering
from utils.helpers import REF_YEAR, fmt_full, fmt_inr, safe_mode
from utils.model import CLASSES, predict_one


def _opts(series, default=None):
    vals = sorted(series.dropna().astype(str).unique())
    return vals, (vals.index(str(default)) if default is not None and str(default) in vals else 0)


def render(df, bundle) -> None:
    animations.page_header("AI Price Prediction Engine", "Describe a car, get an instant resale estimate", "🤖", "#00e676")
    styles.section("Describe the car", "🚘")

    brands = df["brand"].value_counts().index.tolist()
    c1, c2 = st.columns(2)
    brand = c1.selectbox("Brand", brands, key="pp_brand")
    fams = df.loc[df["brand"] == brand, "model_family"].value_counts().index.tolist()
    fam = c2.selectbox("Model family", fams, key=f"pp_fam_{brand}")
    sub = df[df["model_family"] == fam]
    variants = sub["model_name"].dropna().value_counts().index.tolist() or [fam]
    variant = st.selectbox("Variant / trim (model name)", variants, key=f"pp_var_{fam}")
    k = f"{fam}"  # widget keys change with the model so defaults follow it

    y0, y1 = int(df["registered_year"].min()), REF_YEAR
    ymed = int(np.clip(sub["registered_year"].median() if sub["registered_year"].notna().any() else 2016, y0, y1))
    kmed = float(sub["kms_driven"].median()) if sub["kms_driven"].notna().any() else 50000.0

    a, b, c = st.columns(3)
    year = a.slider("Registered year", y0, y1, ymed, key=f"pp_year_{k}")
    kms = b.number_input("Kilometres driven", 0, 1_000_000, int(min(max(kmed, 0), 1_000_000)), 1000, key=f"pp_kms_{k}")
    fv, fi = _opts(df["fuel_type"], safe_mode(sub["fuel_type"], "Petrol"))
    fuel = c.selectbox("Fuel type", fv, fi, key=f"pp_fuel_{k}")

    d, e, f = st.columns(3)
    tv, ti = _opts(df["transmission_type"], safe_mode(sub["transmission_type"], "Manual"))
    trans = d.selectbox("Transmission", tv, ti, key=f"pp_tr_{k}")
    ov, oi = _opts(df["owner_type"], "First Owner")
    owner = e.selectbox("Owner type", ov, oi, key=f"pp_ow_{k}")
    iv, ii = _opts(df["insurance"], safe_mode(sub["insurance"], "Comprehensive"))
    ins = f.selectbox("Insurance", iv, ii, key=f"pp_in_{k}")

    g, h, i = st.columns(3)
    bv, bi = _opts(df["body_type"], safe_mode(sub["body_type"], "Hatchback"))
    body = g.selectbox("Body type", bv, bi, key=f"pp_bd_{k}")
    cv, ci = _opts(df["city"], safe_mode(df["city"]))
    city = h.selectbox("City", cv, ci, key=f"pp_ct_{k}")
    seat_vals = sorted(int(s) for s in df["seats"].dropna().unique())
    sdef = int(safe_mode(sub["seats"], 5) or 5)
    seats = i.selectbox("Seats", seat_vals, seat_vals.index(sdef) if sdef in seat_vals else 0, key=f"pp_st_{k}")

    electric = fuel == "Electric"
    j, l, m = st.columns(3)
    eng_def = 0 if electric else int(sub["engine_capacity"].median()) if sub["engine_capacity"].notna().any() else 1200
    eng = j.number_input("Engine capacity (cc)", 0, 8000, eng_def, 50, disabled=electric, key=f"pp_en_{k}_{fuel}")
    pw_def = float(sub["max_power"].median()) if sub["max_power"].notna().any() else 80.0
    power = l.number_input("Max power (bhp)", 1.0, 1000.0, float(round(pw_def, 1)), 1.0, key=f"pp_pw_{k}")
    ml_def = float(sub["mileage"].median()) if sub["mileage"].notna().any() else 18.0
    mil = m.number_input("Mileage (kmpl / km per kg)", 0.0, 100.0, float(round(ml_def, 1)), 0.5, disabled=electric, key=f"pp_ml_{k}_{fuel}")

    problems = []
    if not electric and eng < 500: problems.append("Engine capacity looks too small for a non-electric car (minimum 500 cc).")
    if not electric and mil <= 0: problems.append("Mileage must be greater than 0.")
    if kms > 40_000 * max(REF_YEAR - year, 1): problems.append("Kilometres driven look unrealistic for the car's age.")
    for p in problems:
        st.warning(p, icon="⚠️")

    if st.button("⚡ Predict resale price", type="primary", key="pp_go", disabled=bool(problems)):
        slot = st.empty()
        slot.markdown(animations.driving_loader(), unsafe_allow_html=True)
        unit_s = df.loc[df["fuel_type"] == fuel, "mileage_unit"].dropna()
        row = {"registered_year": year, "engine_capacity": 0 if electric else eng, "kms_driven": kms, "max_power": power,
               "seats": seats, "mileage": np.nan if electric else mil, "mileage_was_missing": int(electric),
               "insurance": ins, "transmission_type": trans, "owner_type": owner, "fuel_type": fuel,
               "mileage_unit": np.nan if electric else (safe_mode(unit_s, "kmpl")), "city": city, "brand": brand,
               "body_type": body, "model_family": fam, "model_name": variant}
        try:
            res = predict_one(bundle, row)
            seg = clustering.predict_segment(clustering.compute(df, len(df)), row)
            time.sleep(1.1)
            st.session_state["pp_result"] = {"res": res, "brand": brand, "fam": fam, "year": year, "kms": kms,
                                             "variant": variant, "segment": seg}
            st.session_state["pp_celebrate"] = True
        except Exception as exc:  # never show a raw traceback
            st.session_state.pop("pp_result", None)
            st.error(f"Sorry, the prediction failed ({type(exc).__name__}). Please adjust the inputs and try again.")
        slot.empty()

    out = st.session_state.get("pp_result")
    if not out:
        styles.note("Pick a car above and press <b>Predict resale price</b>. Defaults are filled from the median of the chosen model.")
        return
    _show(df, bundle, out)


def _show(df, bundle, out) -> None:
    res, fam, year = out["res"], out["fam"], out["year"]
    price, mae = res["price"], bundle["mae"]
    q1, q2 = bundle["cutoffs"]
    if st.session_state.pop("pp_celebrate", False):
        st.balloons()

    styles.section("Your estimate", "🏁")
    st.markdown(f'<div class="bigprice">{fmt_inr(price)}</div><div style="color:#9fb6e0">{fmt_full(price)} '
                f'&nbsp;|&nbsp; {out["brand"]} {fam.replace(out["brand"], "").strip()} ({year}) &middot; {out.get("variant", "")}</div>', unsafe_allow_html=True)

    lo, hi = max(price - mae, price * 0.5), price + mae
    peers = df[(df["model_family"] == fam) & (df["registered_year"].between(year - 1, year + 1))]
    if len(peers) < 3:
        peers = df[df["model_family"] == fam]
    market = float(peers["resale_price"].median()) if len(peers) else float("nan")
    diff = (price - market) / market if market == market and market > 0 else 0.0
    badge = ("bg-up", f"▲ {diff:.0%} above the market median") if diff > .05 else (
        ("bg-dn", f"▼ {abs(diff):.0%} below the market median") if diff < -.05 else ("bg-eq", "● In line with the market"))
    st.markdown(f'<span class="badge {badge[0]}">{badge[1]}</span>'
                f'<span class="badge bg-eq">Price class: {res["class"].upper()}</span>'
                f'<span class="badge bg-eq">Segment: {out.get("segment", "-")}</span>', unsafe_allow_html=True)

    c1, c2 = st.columns([1.2, 1])
    with c1:
        gmax = max(price * 1.6, q2 * 1.6)
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=price, number=dict(valueformat=",.0f", prefix="₹ "),
            gauge=dict(axis=dict(range=[0, gmax]), bar=dict(color="#00e5ff"),
                       steps=[dict(range=[0, q1], color="rgba(0,230,118,.35)"), dict(range=[q1, q2], color="rgba(255,184,0,.35)"),
                              dict(range=[q2, gmax], color="rgba(255,46,147,.35)")],
                       threshold=dict(line=dict(color="#fff", width=3), value=price))))
        charts.show(charts.style(fig, f"Likely range: {fmt_inr(lo)} to {fmt_inr(hi)}", 320), "pp_gauge")
    with c2:
        p = res["proba"]
        fig = px.bar(x=CLASSES, y=[p[c] for c in CLASSES], color=CLASSES,
                     color_discrete_map={"low": "#00e676", "medium": "#ffb800", "large": "#ff2e93"},
                     text=[f"{p[c]:.0%}" for c in CLASSES])
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Probability", yaxis_range=[0, 1])
        charts.show(charts.style(fig, "Price-class probabilities", 320), "pp_proba")
    st.caption(f"Range = prediction ± the model's average error ({fmt_inr(mae)}). Second opinion (Ridge with model-name words): {fmt_inr(res['second'])}. "
               f"Class cut-offs: low < {fmt_inr(q1)} < medium < {fmt_inr(q2)} < large.")

    fam_df = df[df["model_family"] == fam]
    dep = fam_df.groupby("registered_year")["resale_price"].median().reset_index()
    if len(dep) < 3:
        dep = df[df["brand"] == out["brand"]].groupby("registered_year")["resale_price"].median().reset_index()
    fig = px.line(dep, x="registered_year", y="resale_price", markers=True)
    fig.add_trace(go.Scatter(x=[year], y=[price], mode="markers", name="Your car",
                             marker=dict(size=16, color="#ff2e93", line=dict(color="#fff", width=2))))
    fig.update_layout(xaxis_title="Registered year", yaxis_title="Median price (₹)")
    charts.show(charts.style(fig, "Depreciation curve and your car", 360), "pp_dep")

    styles.section("Similar cars on the market", "🔎")
    if len(fam_df):
        s = fam_df.copy()
        s["score"] = (s["registered_year"].fillna(year) - year).abs() + (s["kms_driven"].fillna(out["kms"]) - out["kms"]).abs() / 25000
        s = s.nsmallest(6, "score")
        t = s[["full_name", "registered_year", "kms_driven", "fuel_type", "owner_type", "city", "resale_price"]].copy()
        t["resale_price"] = t["resale_price"].map(fmt_inr)
        charts.table(t.rename(columns=lambda c: c.replace("_", " ").title()))
    else:
        charts.empty("No similar listings found.")
