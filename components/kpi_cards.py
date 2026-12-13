"""Animated glass KPI cards."""
from html import escape

import streamlit as st

ACCENTS = ["#00e5ff", "#ff2e93", "#ffb800", "#7c4dff", "#00e676", "#ff6e40", "#40c4ff", "#e040fb"]


def render(items) -> None:
    """items: list of (icon, label, value, sub)."""
    cards = []
    for i, (icon, label, value, sub) in enumerate(items):
        cards.append(
            f'<div class="kpi" style="--accent:{ACCENTS[i % len(ACCENTS)]};animation-delay:{i * 0.07:.2f}s">'
            f'<div class="ic">{icon}</div><div class="v">{escape(str(value))}</div>'
            f'<div class="l">{escape(str(label))}</div><div class="s">{escape(str(sub))}</div></div>')
    st.markdown('<div class="kpi-grid">' + "".join(cards) + "</div>", unsafe_allow_html=True)
