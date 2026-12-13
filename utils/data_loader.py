"""Data loading + cleaning. Mirrors the cleaning steps of ML-PRO_CAR_RESALE_v4.ipynb exactly."""
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st
from sklearn.model_selection import train_test_split

from utils.helpers import REF_YEAR, find_data_file

BODY_OK = ["Hatchback", "Sedan", "SUV", "MUV", "Minivans", "Pickup", "Coupe", "Wagon", "Convertibles"]
BODY_RULES = [
    ("Maruti Eeco|Maruti Omni|Maruti Versa", "Minivans"),
    ("Maruti SX4", "Sedan"),
    ("Maruti Wagon R", "Hatchback"),
    ("Tata Sumo", "MUV"),
    ("Tata Winger", "Minivans"),
    ("Tata New Safari", "SUV"),
    ("Tata Indigo Marina", "Wagon"),
    ("Tata Xenon", "Pickup"),
    ("SLK-Class|Cabriolet|cabriolet", "Convertibles"),
    ("Mercedes-Benz A Class|Mercedes-Benz B Class", "Hatchback"),
    ("S-Class Maybach", "Sedan"),
    ("Mahindra Scorpio|Mahindra KUV|Mahindra Bolero DI", "SUV"),
    ("Mahindra Bolero Camper", "Pickup"),
    ("Jaguar XK R V8 Coupe", "Coupe"),
    ("BMW 6 Series", "Coupe"),
    ("BMW 7 Series", "Sedan"),
    ("Honda Civic", "Sedan"),
    ("Honda Mobilio", "MUV"),
    ("Chevrolet|Toyota|Datsun", "MUV"),
    ("Porsche", "Coupe"),
    ("Volvo", "Hatchback"),
    ("Hyundai|Skoda", "Sedan"),
    ("Isuzu", "Pickup"),
]


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.drop(columns=[c for c in raw.columns if c.startswith("Unnamed")]).copy()
    df = df.drop_duplicates().reset_index(drop=True)

    # price -> INR
    s = df["resale_price"].astype(str).str.replace("₹", "", regex=False).str.replace(",", "", regex=False)
    v = pd.to_numeric(s.str.extract(r"([\d.]+)")[0], errors="coerce")
    k = np.select([s.str.contains("Lakh"), s.str.contains("Crore")], [1e5, 1e7], 1)
    df["resale_price"] = v * k

    # year / engine / kms
    df["registered_year"] = pd.to_numeric(df["registered_year"].astype(str).str.extract(r"(\d{4})")[0], errors="coerce")
    df["engine_capacity"] = pd.to_numeric(df["engine_capacity"].astype(str).str.replace(" cc", "", regex=False), errors="coerce")
    df["kms_driven"] = pd.to_numeric(df["kms_driven"].astype(str).str.replace(r"[^\d]", "", regex=True), errors="coerce")

    # invalid values
    df.loc[df["fuel_type"] == "Electric", "engine_capacity"] = 0
    df.loc[df["kms_driven"] > 1e6, "kms_driven"] = np.nan
    age = (REF_YEAR - df["registered_year"]).clip(lower=1)
    df.loc[df["kms_driven"] / age > 150000, "kms_driven"] = np.nan

    # power -> bhp
    pw = df["max_power"].astype(str).str.lower()
    pv = pd.to_numeric(pw.str.extract(r"([\d.]+)")[0], errors="coerce")
    pu = pw.str.extract(r"[\d.]+\s*(ps|kw|bhp|hp)")[0]
    df["max_power"] = pv * pu.map({"ps": 0.98632, "kw": 1.34102}).fillna(1)

    # mileage
    mu = df["mileage"].astype(str).str.extract(r"([\d.]+)\s*(\S+)")
    df["mileage"] = pd.to_numeric(mu[0], errors="coerce")
    df["mileage_unit"] = mu[1]
    el = df["fuel_type"] == "Electric"
    df.loc[el, "mileage"] = np.nan
    df.loc[el, "mileage_unit"] = np.nan
    df["mileage_was_missing"] = df["mileage"].isnull().astype(int)

    # insurance
    df["insurance"] = df["insurance"].replace({"Third Party insurance": "Third Party", "1": np.nan, "2": np.nan})

    # body type
    for pat, val in BODY_RULES:
        bad = ~df["body_type"].isin(BODY_OK) & df["full_name"].str.contains(pat, na=False)
        df.loc[bad, "body_type"] = val
    df.loc[~df["body_type"].isin(BODY_OK), "body_type"] = "Unknown"

    # brand + model family
    df["brand"] = df["full_name"].str.split().str[1].replace(
        {"Land": "Land Rover", "OpelCorsa": "Opel", "Hindustan": "Hindustan Motors"})
    mn = df["full_name"].str.replace(r"^\d{4}\s+", "", regex=True)
    mn = pd.Series([m.replace(b, "", 1).strip() for m, b in zip(mn, df["brand"].astype(str))], index=df.index)
    first = mn.str.split().str[0].fillna("")
    df["model_name"] = mn
    df["model_family"] = (df["brand"].astype(str) + " " + first).str.strip()

    df = df.dropna(subset=["resale_price"]).reset_index(drop=True)  # missing years are imputed in the pipeline, like the notebook
    return add_price_class(df)


def split_index(n: int):
    """Same split as the notebook: test_size=0.2, random_state=42."""
    return train_test_split(np.arange(n), test_size=0.2, random_state=42)


def price_cutoffs(df: pd.DataFrame):
    tr, _ = split_index(len(df))
    q1, q2 = df["resale_price"].iloc[tr].quantile([1 / 3, 2 / 3])
    return float(q1), float(q2)


def add_price_class(df: pd.DataFrame) -> pd.DataFrame:
    q1, q2 = price_cutoffs(df)
    df["price_class"] = pd.cut(df["resale_price"], bins=[0, q1, q2, np.inf],
                               labels=["low", "medium", "large"]).astype(str)
    return df


@st.cache_data(show_spinner=False)
def load_clean_data() -> pd.DataFrame:
    path = find_data_file()
    if path is None:
        raise FileNotFoundError("car_resale_prices.csv was not found in the /data folder.")
    return clean(pd.read_csv(path))


@st.cache_data(show_spinner=False)
def dataset_info() -> dict:
    path = find_data_file()
    raw = pd.read_csv(path)
    raw = raw.drop(columns=[c for c in raw.columns if c.startswith("Unnamed")])
    return {"raw_rows": int(len(raw)), "duplicates": int(raw.duplicated().sum())}
