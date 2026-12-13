"""Model comparison, confusion matrices, feature importance."""
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from components import animations, charts, kpi_cards, styles
from utils.helpers import fmt_inr
from utils.model import CLASSES


def render(df, bundle) -> None:
    animations.page_header("Model Performance", "How well do the models understand the market?", "🧠", "#7c4dff")
    reg, clf = bundle["reg_res"], bundle["clf_res"]
    best = clf.loc[clf["test_acc"].idxmax()]
    kpi_cards.render([
        ("🌲", "Random Forest R²", f"{bundle['r2']:.3f}", "price regression"),
        ("📏", "Mean abs. error", fmt_inr(bundle["mae"]), "on the test set"),
        ("🎯", f"{best['model']} accuracy", f"{best['test_acc']:.1%}", f"Macro F1 {best['f1_macro']:.3f}"),
        ("🎲", "Baseline accuracy", f"{bundle['baseline']:.1%}", "always guess the majority"),
    ])
    t1, t2, t3 = st.tabs(["📈 Regression", "🧩 Classification", "🔬 Diagnostics"])
    with t1:
        c1, c2 = st.columns(2)
        with c1:
            fig = px.bar(reg, x="model", y="r2", color="model", text=reg["r2"].round(3))
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="R²", yaxis_range=[0, 1])
            charts.show(charts.style(fig, "R² by model (higher is better)"), "mp_r2")
        with c2:
            fig = px.bar(reg, x="model", y="mae", color="model", text=reg["mae"].map(fmt_inr))
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="MAE (₹)")
            charts.show(charts.style(fig, "Mean absolute error (lower is better)"), "mp_mae")
        p = bundle["progression"]
        fig = px.line(p, x="step", y="r2", markers=True, text=p["r2"].round(3))
        fig.update_traces(textposition="top center", line=dict(width=4))
        fig.update_layout(xaxis_title="", yaxis_title="R²")
        charts.show(charts.style(fig, "Linear regression improvement: log target, then model family"), "mp_prog")
    with t2:
        c1, c2 = st.columns(2)
        with c1:
            m = clf.melt(id_vars="model", value_vars=["test_acc", "f1_macro"], var_name="metric", value_name="score")
            fig = px.bar(m, x="model", y="score", color="metric", barmode="group")
            fig.add_hline(y=bundle["baseline"], line_dash="dash", line_color="#ffb800", annotation_text="baseline")
            fig.update_layout(yaxis_range=[0, 1], xaxis_title="", yaxis_title="Score")
            charts.show(charts.style(fig, "Accuracy and macro F1"), "mp_clf")
        with c2:
            name = st.selectbox("Confusion matrix for", list(bundle["cms"]), index=list(bundle["cms"]).index("SVM"), key="mp_cm")
            fig = px.imshow(bundle["cms"][name], x=CLASSES, y=CLASSES, text_auto=True, color_continuous_scale=charts.SCALE)
            fig.update_layout(xaxis_title="Predicted", yaxis_title="Actual", coloraxis_showscale=False)
            charts.show(charts.style(fig, f"{name}: confusion matrix"), "mp_cmfig")
        t = clf.copy()
        t[["train_acc", "test_acc", "f1_macro"]] = t[["train_acc", "test_acc", "f1_macro"]].round(3)
        charts.table(t.rename(columns={"model": "Model", "train_acc": "Train acc", "test_acc": "Test acc", "f1_macro": "Macro F1"}))
    with t3:
        s = bundle["sample"]
        lim = float(max(s["actual"].max(), s["predicted"].max()))
        fig = px.scatter(s, x="actual", y="predicted", opacity=.5, log_x=True, log_y=True)
        fig.add_trace(go.Scatter(x=[5e4, lim], y=[5e4, lim], mode="lines", line=dict(color="#ffb800", dash="dash"), name="perfect"))
        fig.update_layout(xaxis_title="Actual price (₹)", yaxis_title="Predicted price (₹)")
        charts.show(charts.style(fig, "Random Forest: predicted vs actual (log axes)", 460), "mp_pva")
        c1, c2 = st.columns(2)
        with c1:
            res = (s["predicted"] - s["actual"]) / 1e5
            fig = px.histogram(res, nbins=60, color_discrete_sequence=["#ff2e93"])
            fig.update_layout(showlegend=False, xaxis_title="Error (₹ Lakh)", yaxis_title="Count")
            charts.show(charts.style(fig, "Residual distribution"), "mp_res")
        with c2:
            imp = bundle["importance"].head(10).sort_values("importance")
            fig = px.bar(imp, x="importance", y="feature", orientation="h", color="importance", color_continuous_scale=charts.SCALE)
            fig.update_layout(coloraxis_showscale=False, xaxis_title="Importance", yaxis_title="")
            charts.show(charts.style(fig, "Feature importance (Random Forest)"), "mp_imp")
        styles.note("Engine power and registration year dominate the price. Adding the <b>model family</b> lifted Linear Regression "
                    "from R² 0.80 to 0.85, and the SVM classifier is the best at sorting cars into price classes.")
