"""
📊 Hyderabad — Market Analytics dashboard.
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.styling import metric_card
from utils.charts import palette, theme_fig, show_chart

BG = "#0F1A2B"
HAIRLINE = "#24354F"


@st.cache_data(show_spinner=False)
def _load_df():
    return pd.read_csv("data/hyderabad_clean.csv")


def render():
    df = _load_df()
    pal = palette("Hyderabad")

    st.markdown(
        """
<div class="hero">
  <h1>📊 Hyderabad — Market Analytics</h1>
  <p>Explore price trends, locality rankings, BHK mix and amenity influence across Hyderabad.</p>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown("### ")
    f1, f2, f3 = st.columns(3)
    prop_filter = f1.multiselect("Property types",
                                  sorted(df["PROPERTY_TYPE"].unique()),
                                  default=["Residential Apartment"])
    bhk_filter = f2.multiselect("BHK",
                                 sorted(df["BEDROOM_NUM"].unique()),
                                 default=[b for b in [2, 3, 4] if b in df["BEDROOM_NUM"].unique()])
    budget_max = f3.slider("Max price (₹ Cr)", 0.1, 30.0, 10.0)

    d = df[df["PROPERTY_TYPE"].isin(prop_filter)] if prop_filter else df
    d = d[d["BEDROOM_NUM"].isin(bhk_filter)] if bhk_filter else d
    d = d[d["PRICE_LAKHS"] <= budget_max * 100]

    if d.empty:
        st.warning("No listings match the current filters — try widening them.")
        return

    c1, c2, c3, c4 = st.columns(4)
    med = d["PRICE_LAKHS"].median()
    c1.markdown(metric_card("Listings", f"{len(d):,}", "after filters"), unsafe_allow_html=True)
    c2.markdown(metric_card("Median price",
                             f"₹{med/100:.2f} Cr" if med >= 100 else f"₹{med:.1f} L",
                             "50th percentile"), unsafe_allow_html=True)
    c3.markdown(metric_card("Median ₹/sqft",
                             f"₹{int(d['PPS'].median()):,}",
                             "market rate"), unsafe_allow_html=True)
    c4.markdown(metric_card("Localities",
                             f"{d['LOCALITY'].nunique()}",
                             "in current view"), unsafe_allow_html=True)

    st.markdown("### ")

    r1c1, r1c2 = st.columns([1.6, 1])

    loc_stat = (d.groupby("LOCALITY")
                  .agg(median_price=("PRICE_LAKHS", "median"),
                       count=("PRICE_LAKHS", "count"))
                  .reset_index()
                  .query("count >= 10")
                  .sort_values("median_price", ascending=True)
                  .tail(20))

    if not loc_stat.empty:
        fig1 = px.bar(
            loc_stat, x="median_price", y="LOCALITY", orientation="h",
            color="median_price", color_continuous_scale=pal["scale"],
            labels={"median_price": "Median Price (₹ L)", "LOCALITY": ""},
            custom_data=["count"],
        )
        fig1.update_traces(
            marker_line_width=0,
            hovertemplate="<b>%{y}</b><br>Median price ₹%{x:.1f} L<br>%{customdata[0]} listings<extra></extra>",
        )
        fig1.update_coloraxes(showscale=False)
        theme_fig(fig1, height=520, title="Top 20 localities by median price")
        with r1c1:
            show_chart(fig1, key="hyd_locality_bar")
    else:
        r1c1.info("Not enough listings per locality (need ≥10) for this ranking with current filters.")

    bhk_stat = d["BEDROOM_NUM"].value_counts().reset_index()
    bhk_stat.columns = ["BHK", "count"]
    bhk_stat = bhk_stat[bhk_stat["BHK"] > 0].sort_values("BHK")
    fig2 = px.pie(
        bhk_stat, names="BHK", values="count", hole=0.58,
        color_discrete_sequence=pal["seq"],
    )
    fig2.update_traces(
        textinfo="percent+label",
        hovertemplate="<b>%{label} BHK</b><br>%{value} listings (%{percent})<extra></extra>",
        marker=dict(line=dict(color=BG, width=2)),
    )
    theme_fig(fig2, height=520, title="BHK distribution")
    with r1c2:
        show_chart(fig2, key="hyd_bhk_pie")

    st.markdown("### ")
    fig3 = px.scatter(
        d.sample(min(2500, len(d)), random_state=1),
        x="AREA_SQFT", y="PRICE_LAKHS",
        color="BEDROOM_NUM", size="AMENITY_COUNT",
        hover_data={"LOCALITY": True, "PROPERTY_TYPE": True, "FURNISH_LABEL": True,
                    "AREA_SQFT": ":,.0f", "PRICE_LAKHS": ":.1f", "BEDROOM_NUM": False},
        color_continuous_scale=pal["scale"],
        labels={"AREA_SQFT": "Area (sqft)", "PRICE_LAKHS": "Price (₹ L)", "BEDROOM_NUM": "BHK"},
    )
    fig3.update_traces(marker=dict(opacity=0.78, line=dict(width=0.5, color=HAIRLINE)))
    theme_fig(fig3, height=500, title="Price vs Area (sample of listings)")
    show_chart(fig3, key="hyd_price_area_scatter")

    r3c1, r3c2 = st.columns(2)

    furn_stat = d.groupby("FURNISH_LABEL")["PRICE_LAKHS"].median().reset_index()
    fig4 = px.bar(
        furn_stat, x="FURNISH_LABEL", y="PRICE_LAKHS",
        color="PRICE_LAKHS", color_continuous_scale=pal["scale"],
        labels={"PRICE_LAKHS": "Median Price (₹ L)", "FURNISH_LABEL": ""},
    )
    fig4.update_traces(
        marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>Median price ₹%{y:.1f} L<extra></extra>",
    )
    fig4.update_coloraxes(showscale=False)
    theme_fig(fig4, height=380, title="Median price by furnishing")
    with r3c1:
        show_chart(fig4, key="hyd_furnish_bar")

    age_stat = d.groupby("AGE_LABEL")["PRICE_LAKHS"].median().reset_index()
    fig5 = px.bar(
        age_stat, x="AGE_LABEL", y="PRICE_LAKHS",
        color="PRICE_LAKHS", color_continuous_scale=pal["scale"],
        labels={"PRICE_LAKHS": "Median Price (₹ L)", "AGE_LABEL": ""},
    )
    fig5.update_traces(
        marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>Median price ₹%{y:.1f} L<extra></extra>",
    )
    fig5.update_coloraxes(showscale=False)
    theme_fig(fig5, height=380, title="Median price by property age")
    with r3c2:
        show_chart(fig5, key="hyd_age_bar")

    st.markdown("### ")
    st.markdown("#### 🏙️ Locality × BHK — median ₹/sqft heatmap")

    pivot = (d[d["BEDROOM_NUM"].between(1, 5)]
               .pivot_table(index="LOCALITY", columns="BEDROOM_NUM",
                            values="PPS", aggfunc="median"))
    pivot = pivot.loc[pivot.count(axis=1) >= 2]
    pivot = pivot.loc[pivot.mean(axis=1).sort_values(ascending=False).index[:25]]

    if not pivot.empty:
        fig6 = go.Figure(data=go.Heatmap(
            z=pivot.values, x=[f"{int(c)} BHK" for c in pivot.columns], y=pivot.index,
            colorscale=[[i / (len(pal["scale"]) - 1), c] for i, c in enumerate(pal["scale"])],
            hovertemplate="<b>%{y}</b> · %{x}<br>₹%{z:,.0f}/sqft<extra></extra>",
        ))
        theme_fig(fig6, height=650, title="Median ₹/sqft — top 25 localities × BHK")
        show_chart(fig6, key="hyd_heatmap")
    else:
        st.info("Not enough BHK variety per locality for a heatmap with current filters.")

    st.markdown("### ")
    st.markdown("#### 🧠 Key insights")

    top_expensive = (d.groupby("LOCALITY")["PPS"].median()
                       .sort_values(ascending=False).head(5))
    cheapest = (d.groupby("LOCALITY")["PPS"].median()
                  .sort_values(ascending=True).head(5))

    ic1, ic2 = st.columns(2)
    with ic1:
        st.markdown("##### 💎 Most expensive (₹/sqft)")
        for loc, val in top_expensive.items():
            st.markdown(f"- **{loc}** — ₹{int(val):,}/sqft")
    with ic2:
        st.markdown("##### 💰 Most affordable (₹/sqft)")
        for loc, val in cheapest.items():
            st.markdown(f"- **{loc}** — ₹{int(val):,}/sqft")