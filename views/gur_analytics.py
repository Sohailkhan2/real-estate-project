"""
📊 Gurgaon — Market Analytics dashboard.
"""
import pickle

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff
import streamlit as st

from utils.styling import metric_card
from utils.charts import palette, theme_fig, show_chart, BG

try:
    from wordcloud import WordCloud
    _HAS_WORDCLOUD = True
except ImportError:
    _HAS_WORDCLOUD = False


@st.cache_data(show_spinner=False)
def _load_df():
    return pd.read_csv("data/data_viz1.csv")


@st.cache_data(show_spinner=False)
def _load_feature_text():
    with open("data/feature_text.pkl", "rb") as f:
        return pickle.load(f)


def render():
    df = _load_df()
    feature_text = _load_feature_text()
    pal = palette("Gurgaon")

    st.markdown(
        """
<div class="hero">
  <h1>📊 Gurgaon — Market Analytics</h1>
  <p>Explore sector price maps, feature trends, BHK mix and price distributions across Gurgaon.</p>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown("### ")
    c1, c2, c3, c4 = st.columns(4)
    med = df["price"].median()
    c1.markdown(metric_card("Listings", f"{len(df):,}", "real listings"), unsafe_allow_html=True)
    c2.markdown(metric_card("Sectors", f"{df['sector'].nunique()}", "across Gurgaon"), unsafe_allow_html=True)
    c3.markdown(metric_card("Median Price", f"₹{med:.2f} Cr", "market benchmark"), unsafe_allow_html=True)
    c4.markdown(metric_card("Median ₹/sqft", f"₹{int(df['price_per_sqft'].median()):,}", "market rate"), unsafe_allow_html=True)

    st.markdown("### ")
    st.markdown("#### 🗺️ Sector Price per Sqft Geomap")

    group_df = df.groupby("sector").mean(numeric_only=True)[[
        "price", "price_per_sqft", "built_up_area", "latitude", "longitude"
    ]]
    fig = px.scatter_map(
        group_df, lat="latitude", lon="longitude", color="price_per_sqft",
        size="built_up_area", color_continuous_scale=pal["scale"],
        zoom=9.5, map_style="carto-darkmatter", height=650,
        hover_name=group_df.index,
        labels={"price_per_sqft": "₹/sqft", "built_up_area": "Avg. area (sqft)"},
    )
    fig.update_traces(
        hovertemplate="<b>%{hovertext}</b><br>₹%{marker.color:,.0f}/sqft<br>Avg. area %{marker.size:,.0f} sqft<extra></extra>"
    )
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)")
    fig.update_coloraxes(colorbar=dict(bgcolor="rgba(0,0,0,0)", tickfont=dict(color="#EDF1F7")))
    show_chart(fig, key="gur_geomap")

    st.markdown("### ")
    st.markdown("#### ☁️ Features Wordcloud")
    if _HAS_WORDCLOUD:
        wordcloud = WordCloud(
            width=900, height=460, background_color=BG,
            colormap="YlOrBr", stopwords={"s"}, min_font_size=10,
        ).generate(str(feature_text))
        wc_fig, ax = plt.subplots(figsize=(9, 4.8))
        wc_fig.patch.set_facecolor(BG)
        ax.imshow(wordcloud, interpolation="bilinear")
        ax.axis("off")
        st.pyplot(wc_fig)
    else:
        st.info("Install the `wordcloud` package to see the amenities wordcloud (see requirements.txt).")

    st.markdown("### ")
    st.markdown("#### 📈 Area vs Price")
    property_type = st.selectbox("Select Property Type", ["flat", "house"], key="gur_scatter_ptype")

    scatter_df = df[df["property_type"] == property_type]
    fig1 = px.scatter(
        scatter_df, x="built_up_area", y="price", color="bedRoom",
        color_continuous_scale=pal["scale"],
        labels={"built_up_area": "Built-up area (sqft)", "price": "Price (₹ Cr)", "bedRoom": "BHK"},
        hover_data={"built_up_area": ":,.0f", "price": ":.2f", "bedRoom": True},
    )
    fig1.update_traces(marker=dict(opacity=0.78, line=dict(width=0.5, color="#24354F")))
    theme_fig(fig1, height=480, title=f"Area vs Price — {property_type.title()}s")
    show_chart(fig1, key="gur_area_price_scatter")

    st.markdown("#### 🥧 BHK Pie Chart")
    sector_options = df["sector"].unique().tolist()
    sector_options.insert(0, "overall")
    selected_sector = st.selectbox("Select Sector", sector_options, key="gur_pie_sector")

    pie_df = df if selected_sector == "overall" else df[df["sector"] == selected_sector]
    fig2 = px.pie(
        pie_df, names="bedRoom", hole=0.58,
        color_discrete_sequence=pal["seq"],
    )
    fig2.update_traces(
        textinfo="percent+label",
        hovertemplate="<b>%{label} BHK</b><br>%{value} listings (%{percent})<extra></extra>",
        marker=dict(line=dict(color=BG, width=2)),
    )
    title = "BHK distribution — overall" if selected_sector == "overall" else f"BHK distribution — {selected_sector.title()}"
    theme_fig(fig2, height=460, title=title)
    show_chart(fig2, key="gur_bhk_pie")

    st.markdown("#### 📦 Side-by-side BHK price comparison")
    box_df = df[df["bedRoom"] <= 4]
    fig3 = px.box(
        box_df, x="bedRoom", y="price", color="bedRoom",
        color_discrete_sequence=pal["seq"],
        labels={"bedRoom": "BHK", "price": "Price (₹ Cr)"},
    )
    fig3.update_traces(hovertemplate="BHK %{x}<br>₹%{y:.2f} Cr<extra></extra>")
    fig3.update_layout(showlegend=False)
    theme_fig(fig3, height=460, title="BHK Price Range")
    show_chart(fig3, key="gur_bhk_box")

    st.markdown("#### 📉 Price distribution by property type")
    house_prices = df[df["property_type"] == "house"]["price"].dropna()
    flat_prices = df[df["property_type"] == "flat"]["price"].dropna()
    dist_fig = ff.create_distplot(
        [house_prices, flat_prices], ["house", "flat"],
        show_hist=False, show_rug=False,
        colors=[pal["seq"][0], pal["seq"][1]],
    )
    dist_fig.update_traces(hovertemplate="₹%{x:.2f} Cr<extra></extra>")
    theme_fig(dist_fig, height=420, title="Price distribution — house vs flat")
    dist_fig.update_xaxes(title="Price (₹ Cr)")
    show_chart(dist_fig, key="gur_price_dist")