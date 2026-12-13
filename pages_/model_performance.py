"""Model comparison, confusion matrices, feature importance."""
import pandas as pd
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
        ("📏", "Lowest error", fmt_inr(reg["mae"].min()), reg.loc[reg["mae"].idxmin(), "model"]),
        ("🎯", f"{best['model']} accuracy", f"{best['test_acc']:.1%}", f"Macro F1 {best['f1_macro']:.3f}"),
        ("🎲", "Baseline accuracy", f"{bundle['baseline']:.1%}", "always guess the majority"),
    ])
    t1, t2, t3, t4 = st.tabs(["📈 Regression", "🧩 Classification", "🔬 Diagnostics", "🔤 Model-name words"])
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
        prog = bundle["progression"]["r2"].round(2).tolist()
        styles.note("Engine power and registration year dominate the price. Linear Regression improved step by step "
                    f"(R² {prog[0]}, then {prog[1]} with the log price, then {prog[2]} with the model family). "
                    "Random Forest has the best R², and Ridge with the model-name words has the lowest error.")
    with t4:
        cv, rr, cc = bundle["notebook_cv"], reg.set_index("model"), clf.set_index("model")
        styles.note("The model name holds the <b>version</b> of the car (for example <i>Alpha</i>, <i>VXI</i>, <i>Diesel</i>), and the "
                    "version changes the price. <b>TF-IDF</b> turns those words into columns (words in fewer than 3 cars are ignored). "
                    "The words are learned only on the training rows, so there is no leakage.")
        c1, c2 = st.columns(2)
        with c1:
            names = ["SVM", "SVM + words"]
            d = pd.DataFrame({"Model": names, "CV macro F1 (notebook)": [cv["svm"][0], cv["svm"][1]],
                              "Test accuracy": [cc.loc[n, "test_acc"] for n in names],
                              "Test macro F1": [cc.loc[n, "f1_macro"] for n in names]}).round(4)
            m = d.melt(id_vars="Model", var_name="metric", value_name="score")
            fig = px.bar(m, x="metric", y="score", color="Model", barmode="group", text=m["score"].round(3))
            fig.update_layout(yaxis_range=[0.8, 0.95], xaxis_title="", yaxis_title="Score")
            charts.show(charts.style(fig, "Classification: SVM with and without words"), "mp_w_clf")
            charts.table(d)
        with c2:
            names = ["Linear Regression (log)", "Ridge (log) + words"]
            d = pd.DataFrame({"Model": names, "CV R² (notebook)": [cv["ridge"][0], cv["ridge"][1]],
                              "Test R²": [rr.loc[n, "r2"] for n in names],
                              "Test MAE (₹)": [round(rr.loc[n, "mae"]) for n in names]})
            fig = px.bar(d, x="Model", y="Test MAE (₹)", color="Model", text=d["Test MAE (₹)"].map(lambda v: f"{v:,.0f}"))
            fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="MAE (₹)")
            charts.show(charts.style(fig, "Regression: error with and without words"), "mp_w_reg")
            charts.table(d)
        styles.note("<b>Why Ridge and not Linear Regression?</b> With thousands of word columns, plain Linear Regression can be unstable "
                    "(its cross-validation R² became negative in the notebook). Ridge keeps the numbers small. The value "
                    "<code>alpha = 3</code> was not tuned.")
