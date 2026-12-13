"""Shared constants and small formatting helpers."""
from __future__ import annotations

from pathlib import Path
import math

ROOT = Path(__file__).resolve().parents[1]
DATA_PATHS = [ROOT / "data" / "car_resale_prices.csv", ROOT / "car_resale_prices.csv"]
MODEL_DIR = ROOT / "models"
REF_YEAR = 2023


def find_data_file() -> Path | None:
    for p in DATA_PATHS:
        if p.exists():
            return p
    return None


def _bad(v) -> bool:
    return v is None or (isinstance(v, float) and math.isnan(v))


def fmt_inr(v) -> str:
    """Compact Indian-rupee format: ₹ 5.45 Lakh / ₹ 1.20 Cr."""
    if _bad(v):
        return "—"
    v = float(v)
    if abs(v) >= 1e7:
        return f"₹ {v / 1e7:.2f} Cr"
    if abs(v) >= 1e5:
        return f"₹ {v / 1e5:.2f} Lakh"
    return f"₹ {v:,.0f}"


def fmt_full(v) -> str:
    return "—" if _bad(v) else f"₹ {float(v):,.0f}"


def fmt_int(v) -> str:
    return "—" if _bad(v) else f"{int(round(float(v))):,}"


def safe_mode(series, default=None):
    s = series.dropna()
    return s.mode().iloc[0] if len(s) else default
