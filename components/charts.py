"""Reusable Plotly helpers with a single neon-dark theme."""
import plotly.graph_objects as go
import streamlit as st

PALETTE = ["#00e5ff", "#ff2e93", "#ffb800", "#7c4dff", "#00e676", "#ff6e40", "#40c4ff", "#e040fb"]
SCALE = [[0, "#1b2a6b"], [0.5, "#7c4dff"], [1, "#ff2e93"]]


def style(fig: go.Figure, title: str | None = None, height: int = 400) -> go.Figure:
    fig.update_layout(
        template="plotly_dark", height=height, colorway=PALETTE,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#cfe8ff"),
        title=dict(text=title, font=dict(family="Orbitron, sans-serif", size=16)) if title else None,
        margin=dict(l=10, r=10, t=55 if title else 20, b=10),
        hoverlabel=dict(bgcolor="#0f1630", font_size=13),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,.06)", zerolinecolor="rgba(255,255,255,.1)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,.06)", zerolinecolor="rgba(255,255,255,.1)")
    return fig


def show(fig: go.Figure, key: str | None = None) -> None:
    try:
        st.plotly_chart(fig, width="stretch", key=key)
    except TypeError:  # older Streamlit
        st.plotly_chart(fig, use_container_width=True, key=key)


def table(df, **kw) -> None:
    try:
        st.dataframe(df, width="stretch", hide_index=True, **kw)
    except TypeError:
        st.dataframe(df, use_container_width=True, hide_index=True, **kw)


def empty(msg: str = "No cars match these filters. Try widening them.") -> None:
    st.info(msg, icon="🚧")
