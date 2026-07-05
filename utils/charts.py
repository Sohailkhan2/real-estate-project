"""
Shared Plotly theme for PropIQ analytics pages.

Keeps every chart consistent with the app's ink-navy / teal (Hyderabad) /
amber (Gurgaon) design system, fixes the deprecated `width="stretch"` kwarg
by using `use_container_width=True` + an explicit `config=`, and centralizes
hover-label styling so tooltips look the same everywhere.
"""
import streamlit as st

BG = "#0F1A2B"
SURFACE = "#16263D"
HAIRLINE = "#24354F"
TEXT = "#EDF1F7"
MUTED = "#93A3BC"
BRASS = "#C9A227"
TEAL = "#2FC7B4"    # Hyderabad accent
AMBER = "#F2A65A"   # Gurgaon accent

# Continuous scales (dark -> accent -> light) for maps / heatmaps / gradients
HYD_SCALE = ["#12283D", "#154B57", "#1F7A83", "#2FC7B4", "#9FF3E3"]
GUR_SCALE = ["#2A1F0D", "#5C3D12", "#A8701F", "#F2A65A", "#FFD9A0"]

# Discrete sequences for categorical series (BHK counts, property types, ...)
HYD_SEQ = ["#2FC7B4", "#C9A227", "#5B8DEF", "#E85C5C", "#9B7EDE", "#4FD1C5"]
GUR_SEQ = ["#F2A65A", "#2FC7B4", "#C9A227", "#8B9BB0", "#E85C5C", "#5B8DEF"]

CHART_CONFIG = {
    "displaylogo": False,
    "displayModeBar": "hover",
    "modeBarButtonsToRemove": ["select2d", "lasso2d", "autoScale2d", "toImage"],
}


def palette(city: str) -> dict:
    """Returns the color set for the given city."""
    if city == "Hyderabad":
        return {"accent": TEAL, "scale": HYD_SCALE, "seq": HYD_SEQ}
    return {"accent": AMBER, "scale": GUR_SCALE, "seq": GUR_SEQ}


def theme_fig(fig, height: int = 420, title: str | None = None):
    """Applies the shared dark theme, grid, hover-label and title styling to a Plotly figure."""
    layout = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color=TEXT, size=13),
        margin=dict(l=12, r=12, t=54 if title else 24, b=12),
        height=height,
        hoverlabel=dict(
            bgcolor=SURFACE,
            bordercolor=HAIRLINE,
            font=dict(family="Inter, sans-serif", color=TEXT, size=12.5),
        ),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=HAIRLINE, borderwidth=1),
    )
    if title:
        layout["title"] = dict(
            text=title,
            font=dict(family="Fraunces, serif", size=17, color=TEXT),
            x=0.01,
            xanchor="left",
        )
    fig.update_layout(**layout)
    fig.update_xaxes(gridcolor=HAIRLINE, zerolinecolor=HAIRLINE, showline=True, linecolor=HAIRLINE)
    fig.update_yaxes(gridcolor=HAIRLINE, zerolinecolor=HAIRLINE, showline=True, linecolor=HAIRLINE)
    return fig


def show_chart(fig, key: str | None = None):
    """Drop-in replacement for st.plotly_chart(fig, width='stretch') — no deprecation warning."""
    st.plotly_chart(fig, use_container_width=True, config=CHART_CONFIG, key=key)