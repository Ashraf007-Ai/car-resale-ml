"""Model training / persistence. Mirrors the notebook pipelines (prep_fe, RF, SVM, ...)."""
from __future__ import annotations

import warnings

import joblib
import numpy as np
import sklearn
import pandas as pd
import streamlit as st
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, mean_absolute_error, r2_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from utils.data_loader import price_cutoffs, split_index
from utils.helpers import MODEL_DIR

warnings.filterwarnings("ignore")

NUM = ["registered_year", "engine_capacity", "kms_driven", "max_power", "seats", "mileage", "mileage_was_missing"]
CAT = ["insurance", "transmission_type", "owner_type", "fuel_type", "mileage_unit", "city", "brand", "body_type"]
CAT_FE = CAT + ["model_family"]
FEATURES = NUM + CAT_FE
CLASSES = ["low", "medium", "large"]
BUNDLE_VERSION = 4
BUNDLE_PATH = MODEL_DIR / "bundle.joblib"


TEXT = "model_name"
FRAME_COLS = FEATURES + [TEXT]
# Cross-validation numbers reported in the notebook (5-fold, train data only); shown on the Model Performance page.
NOTEBOOK_CV = {"svm": (0.8973, 0.9062), "ridge": (0.9175, 0.9276)}


def prep_txt(scale: bool) -> ColumnTransformer:
    """Same preprocessing as prep(), plus TF-IDF on the model name (words in < 3 cars are ignored)."""
    n = [("imp", SimpleImputer(strategy="median"))]
    if scale:
        n.append(("sc", StandardScaler()))
    c = [("imp", SimpleImputer(strategy="most_frequent")), ("oh", OneHotEncoder(handle_unknown="ignore"))]
    return ColumnTransformer([("n", Pipeline(n), NUM), ("c", Pipeline(c), CAT_FE),
                              ("t", TfidfVectorizer(min_df=3), TEXT)])


def prep(scale: bool, cats=CAT_FE) -> ColumnTransformer:
    n = [("imp", SimpleImputer(strategy="median"))]
    if scale:
        n.append(("sc", StandardScaler()))
    c = [("imp", SimpleImputer(strategy="most_frequent")), ("oh", OneHotEncoder(handle_unknown="ignore"))]
    return ColumnTransformer([("n", Pipeline(n), NUM), ("c", Pipeline(c), list(cats))])


def _log_lr(cats=CAT_FE, log=True):
    base = Pipeline([("p", prep(True, cats)), ("m", LinearRegression())])
    if not log:
        return base
    return TransformedTargetRegressor(regressor=base, func=np.log1p, inverse_func=np.expm1)


def _frame(df: pd.DataFrame) -> pd.DataFrame:
    X = df.reindex(columns=FRAME_COLS).copy()
    X[TEXT] = X[TEXT].fillna("").astype(str)
    for c in CAT_FE:
        X[c] = X[c].astype(object).where(X[c].notna(), np.nan)
    for c in NUM:
        X[c] = pd.to_numeric(X[c], errors="coerce")
    return X


def _importances(pipe) -> pd.DataFrame:
    names = pipe.named_steps["p"].get_feature_names_out()
    imp = pipe.named_steps["m"].feature_importances_
    agg: dict[str, float] = {}
    cats_sorted = sorted(CAT_FE, key=len, reverse=True)
    for nm, v in zip(names, imp):
        if nm.startswith("n__"):
            key = nm[3:]
        else:
            body = nm[len("c__"):] if nm.startswith("c__") else nm
            body = body[len("oh__"):] if body.startswith("oh__") else body
            key = next((c for c in cats_sorted if body.startswith(c + "_")), body)
        agg[key] = agg.get(key, 0.0) + float(v)
    out = pd.DataFrame({"feature": list(agg), "importance": list(agg.values())})
    return out.sort_values("importance", ascending=False).reset_index(drop=True)


def train_bundle(df: pd.DataFrame) -> dict:
    X = _frame(df)
    y = df["resale_price"]
    yc = df["price_class"].astype(str)
    tr, te = split_index(len(df))
    Xtr, Xte, ytr, yte = X.iloc[tr], X.iloc[te], y.iloc[tr], y.iloc[te]
    yctr, ycte = yc.iloc[tr], yc.iloc[te]

    # --- regression ---
    reg = {
        "Linear Regression (log)": _log_lr(),
        "Decision Tree": Pipeline([("p", prep(False)), ("m", DecisionTreeRegressor(max_depth=10, random_state=42))]),
        "Random Forest": Pipeline([("p", prep(False)), ("m", RandomForestRegressor(
            100, min_samples_leaf=3, random_state=42, n_jobs=-1))]),
        "Ridge (log) + words": TransformedTargetRegressor(
            regressor=Pipeline([("p", prep_txt(True)), ("m", Ridge(alpha=3))]), func=np.log1p, inverse_func=np.expm1),
    }
    reg_rows, preds = [], {}
    for nm, m in reg.items():
        m.fit(Xtr, ytr)
        p = m.predict(Xte)
        preds[nm] = p
        reg_rows.append([nm, r2_score(yte, p), mean_absolute_error(yte, p)])
    reg_res = pd.DataFrame(reg_rows, columns=["model", "r2", "mae"])

    # linear-regression progression (plain -> log -> log + model family)
    prog = []
    for label, cats, log in [("Linear Regression", CAT, False), ("+ Log target", CAT, True), ("+ Model family", CAT_FE, True)]:
        m = _log_lr(cats, log).fit(Xtr, ytr)
        p = m.predict(Xte)
        prog.append([label, r2_score(yte, p), mean_absolute_error(yte, p)])
    progression = pd.DataFrame(prog, columns=["step", "r2", "mae"])

    # --- classification ---
    clf = {
        "kNN": Pipeline([("p", prep(True)), ("m", KNeighborsClassifier(5))]),
        "Decision Tree": Pipeline([("p", prep(False)), ("m", DecisionTreeClassifier(max_depth=8, random_state=42))]),
        "Random Forest": Pipeline([("p", prep(False)), ("m", RandomForestClassifier(
            100, min_samples_leaf=3, max_features=0.5, random_state=42, n_jobs=-1))]),
        "SVM": Pipeline([("p", prep(True)), ("m", SVC(C=30, gamma=0.01))]),
        "SVM + words": Pipeline([("p", prep_txt(True)), ("m", SVC(C=30, gamma=0.01))]),
    }
    clf_rows, cms = [], {}
    for nm, m in clf.items():
        m.fit(Xtr, yctr)
        p = m.predict(Xte)
        clf_rows.append([nm, accuracy_score(yctr, m.predict(Xtr)), accuracy_score(ycte, p),
                         f1_score(ycte, p, average="macro")])
        cms[nm] = confusion_matrix(ycte, p, labels=CLASSES)
    clf_res = pd.DataFrame(clf_rows, columns=["model", "train_acc", "test_acc", "f1_macro"])
    baseline = float(accuracy_score(ycte, [yctr.mode()[0]] * len(ycte)))

    rf = reg["Random Forest"]
    rng = np.random.RandomState(0)
    idx = rng.choice(len(yte), size=min(2000, len(yte)), replace=False)
    sample = pd.DataFrame({"actual": yte.values[idx], "predicted": preds["Random Forest"][idx]})
    q1, q2 = price_cutoffs(df)

    return {
        "version": BUNDLE_VERSION, "sklearn": sklearn.__version__, "n_rows": len(df),
        "reg": reg, "clf": clf, "reg_res": reg_res, "clf_res": clf_res, "progression": progression,
        "cms": cms, "baseline": baseline, "importance": _importances(rf), "sample": sample,
        "mae": float(reg_res.set_index("model").loc["Random Forest", "mae"]),
        "r2": float(reg_res.set_index("model").loc["Random Forest", "r2"]),
        "cutoffs": (q1, q2), "notebook_cv": NOTEBOOK_CV,
    }


def _valid(b, n_rows: int) -> bool:
    return isinstance(b, dict) and b.get("version") == BUNDLE_VERSION and b.get("sklearn") == sklearn.__version__ and b.get("n_rows") == n_rows


def bundle_exists() -> bool:
    return BUNDLE_PATH.exists()


@st.cache_resource(show_spinner=False)
def get_bundle(_df: pd.DataFrame, n_rows: int) -> dict:
    """Load the saved models, or train them on the first run (cached for the session)."""
    if BUNDLE_PATH.exists():
        try:
            b = joblib.load(BUNDLE_PATH)
            if _valid(b, n_rows):
                return b
        except Exception:
            pass
    b = train_bundle(_df)
    try:
        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        joblib.dump(b, BUNDLE_PATH, compress=3)
    except Exception:
        pass  # saving is best-effort; the app still works
    return b


def predict_one(bundle: dict, row: dict) -> dict:
    """Predict price, price class and class probabilities for a single car."""
    X = _frame(pd.DataFrame([row]))
    price = float(bundle["reg"]["Random Forest"].predict(X)[0])
    second = float(bundle["reg"]["Ridge (log) + words"].predict(X)[0])
    price = max(price, 50_000.0)
    cls = str(bundle["clf"]["SVM + words"].predict(X)[0])
    rf = bundle["clf"]["Random Forest"]
    proba = dict(zip(rf.classes_, rf.predict_proba(X)[0]))
    return {"price": price, "second": max(second, 50_000.0), "class": cls,
            "proba": {c: float(proba.get(c, 0.0)) for c in CLASSES}}
