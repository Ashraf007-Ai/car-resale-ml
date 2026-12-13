"""K-Means customer-style segmentation (mirrors the K-Means section of the notebook)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, silhouette_score
from sklearn.preprocessing import StandardScaler

KM_COLS = ["registered_year", "engine_capacity", "kms_driven", "max_power", "seats", "mileage"]
K = 3
# "Can K-Means help the supervised models?" - 5-fold CV results reported in the notebook.
NOTEBOOK_KM_HELP = pd.DataFrame({
    "version": ["without KMeans", "with KMeans distances", "with KMeans distances (scaled)"],
    "linear_log_cv_r2": [0.9175, 0.9204, 0.9204],
    "svm_cv_f1": [0.8921, 0.8850, 0.8911],
})


def _prep(frame: pd.DataFrame, med: pd.Series | None = None):
    d = frame[KM_COLS].copy()
    d["kms_driven"] = np.log1p(d["kms_driven"])
    med = d.median() if med is None else med
    return d.fillna(med), med


def _name_clusters(profile: pd.DataFrame) -> dict:
    big = profile["engine_capacity"].idxmax()
    rest = profile.drop(index=big)
    new = rest["registered_year"].idxmax()
    old = [i for i in rest.index if i != new][0]
    return {big: "Big & powerful", new: "Newer, low kms", old: "Older & compact"}


@st.cache_data(show_spinner=False)
def compute(_df: pd.DataFrame, n_rows: int) -> dict:
    data, med = _prep(_df)
    scaler = StandardScaler().fit(data)
    X = scaler.transform(data)

    ks = list(range(2, 9))
    inertia, sil, labs = [], [], {}
    for k in ks:
        m = KMeans(n_clusters=k, n_init=10, random_state=42).fit(X)
        inertia.append(float(m.inertia_))
        sil.append(float(silhouette_score(X, m.labels_, sample_size=5000, random_state=42)))
        labs[k] = m.labels_
    elbow = pd.DataFrame({"k": ks, "inertia": inertia, "silhouette": sil})

    km = KMeans(n_clusters=K, n_init=10, random_state=42).fit(X)
    labels = km.labels_
    profile = _df[KM_COLS + ["resale_price"]].assign(cluster=labels).groupby("cluster").median().round(1)
    profile["cars"] = pd.Series(labels).value_counts().sort_index()
    names = _name_clusters(profile)
    profile.insert(0, "segment", [names[i] for i in profile.index])

    cross = pd.crosstab(labels, _df["price_class"], normalize="index")[["low", "medium", "large"]]
    cross.index = [names[i] for i in cross.index]

    lp = np.log(_df["resale_price"].values)
    tot = ((lp - lp.mean()) ** 2).sum()
    rows = []
    for k in (2, 3, 4):
        lab = labs[k]
        within = sum(((lp[lab == j] - lp[lab == j].mean()) ** 2).sum() for j in range(k))
        rows.append([k, sil[k - 2], adjusted_rand_score(_df["price_class"], lab),
                     normalized_mutual_info_score(_df["price_class"], lab), 1 - within / tot])
    check = pd.DataFrame(rows, columns=["k", "silhouette", "ari", "nmi", "price_var_explained"])

    pts = PCA(n_components=2, random_state=42).fit_transform(X)
    idx = np.random.RandomState(0).choice(len(pts), size=min(5000, len(pts)), replace=False)
    pca = pd.DataFrame({"pca1": pts[idx, 0], "pca2": pts[idx, 1], "segment": [names[i] for i in labels[idx]]})
    return {"elbow": elbow, "profile": profile, "crosstab": cross, "check": check, "pca": pca, "names": names,
            "scaler": scaler, "km": km, "median": med}


def predict_segment(clu: dict, row: dict) -> str:
    frame = pd.DataFrame([{c: row.get(c, np.nan) for c in KM_COLS}]).astype(float)
    d, _ = _prep(frame, clu["median"])
    return clu["names"][int(clu["km"].predict(clu["scaler"].transform(d))[0])]
