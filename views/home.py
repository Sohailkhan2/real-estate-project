"""
🏠 PropIQ — Home page.

City-agnostic landing page. Shows a snapshot of both cities and lets the
user jump straight into either city's suite from here as well as from the
sidebar city switcher.
"""
import json

import pandas as pd
import streamlit as st

from utils.styling import metric_card


@st.cache_data(show_spinner=False)
def _load_hyd():
    df = pd.read_csv("data/hyderabad_clean.csv")
    with open("models/model_meta.json") as fp:
        meta = json.load(fp)
    return df, meta


@st.cache_data(show_spinner=False)
def _load_gur():
    df = pd.read_csv("data/data_viz1.csv")
    return df


def _fmt_price(v_lakhs: float) -> str:
    return f"₹{v_lakhs/100:.2f} Cr" if v_lakhs >= 100 else f"₹{v_lakhs:.1f} L"


def render():
    hyd_df, hyd_meta = _load_hyd()
    gur_df = _load_gur()

    st.markdown(
        """
<div class="hero">
  <h1>🏠 PropIQ — Multi-City Real Estate AI Suite</h1>
  <p>Price prediction · Smart recommendations · Market analytics for
     <b>Hyderabad</b> and <b>Gurgaon</b> — powered by end-to-end ML pipelines
     trained on real listing data.</p>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown("### ")
    st.info("👈 Pick a city in the sidebar to switch the navigation between the **Hyderabad** "
             "and **Gurgaon** apps — Price Predictor, Recommendations and Analytics pages will "
             "update automatically.")

    st.markdown("### ")
    st.markdown("## 🌆 Choose your city")

    col_hyd, col_gur = st.columns(2)

    # ---------------- Hyderabad card ----------------
    with col_hyd:
        st.markdown(
            """
<div class="metric-card" style="height:100%;">
  <div class="metric-value" style="font-size:1.6rem;">🏙️ Hyderabad</div>
  <div class="metric-sub" style="margin:.3rem 0 1rem;">Secunderabad included</div>
</div>
""",
            unsafe_allow_html=True,
        )
        h1, h2 = st.columns(2)
        med_price = hyd_df["PRICE_LAKHS"].median()
        h1.markdown(metric_card("Listings", f"{len(hyd_df):,}", "after cleaning"), unsafe_allow_html=True)
        h2.markdown(metric_card("Localities", f"{hyd_df['LOCALITY'].nunique()}", "across the city"), unsafe_allow_html=True)
        h3, h4 = st.columns(2)
        h3.markdown(metric_card("Median Price", _fmt_price(med_price), "market benchmark"), unsafe_allow_html=True)
        h4.markdown(metric_card("Model R²", f"{hyd_meta['test_r2']*100:.1f}%", "GBM regressor"), unsafe_allow_html=True)
        st.markdown("#### ")
        if st.button("Explore Hyderabad →", width="stretch", type="primary", key="go_hyd"):
            st.session_state.city = "Hyderabad"
            st.rerun()

    # ---------------- Gurgaon card ----------------
    with col_gur:
        st.markdown(
            """
<div class="metric-card" style="height:100%;">
  <div class="metric-value" style="font-size:1.6rem;">🏙️ Gurgaon</div>
  <div class="metric-sub" style="margin:.3rem 0 1rem;">NCR flats & houses</div>
</div>
""",
            unsafe_allow_html=True,
        )
        g1, g2 = st.columns(2)
        med_price_cr = gur_df["price"].median()
        g1.markdown(metric_card("Listings", f"{len(gur_df):,}", "real listings"), unsafe_allow_html=True)
        g2.markdown(metric_card("Sectors", f"{gur_df['sector'].nunique()}", f"{gur_df['society'].nunique()} societies"), unsafe_allow_html=True)
        g3, g4 = st.columns(2)
        g3.markdown(metric_card("Median Price", f"₹{med_price_cr:.2f} Cr", "market benchmark"), unsafe_allow_html=True)
        g4.markdown(metric_card("Model", "RandomForest", "trained on log-price"), unsafe_allow_html=True)
        st.markdown("#### ")
        if st.button("Explore Gurgaon →", width="stretch", type="primary", key="go_gur"):
            st.session_state.city = "Gurgaon"
            st.rerun()

    # ---------------- Feature intro ----------------
    st.markdown("### ")
    st.markdown("## 🚀 What's inside — both cities")

    fcol1, fcol2, fcol3 = st.columns(3)
    with fcol1:
        st.markdown(
            """
<div class="metric-card" style="height:100%;">
  <div class="metric-label">Page 1</div>
  <div class="metric-value" style="font-size:1.4rem;">🎯 Price Predictor</div>
  <div class="metric-sub" style="margin-top:.6rem; font-size:.9rem; line-height:1.5;">
    Enter locality/sector, BHK, area, amenities → get an instant price
    estimate from a trained regression model.
  </div>
</div>
""", unsafe_allow_html=True)

    with fcol2:
        st.markdown(
            """
<div class="metric-card" style="height:100%;">
  <div class="metric-label">Page 2</div>
  <div class="metric-value" style="font-size:1.4rem;">💡 Recommendations</div>
  <div class="metric-sub" style="margin-top:.6rem; font-size:.9rem; line-height:1.5;">
    Content-based recommenders — cosine similarity on amenities,
    location and numeric features — surface the most similar listings.
  </div>
</div>
""", unsafe_allow_html=True)

    with fcol3:
        st.markdown(
            """
<div class="metric-card" style="height:100%;">
  <div class="metric-label">Page 3</div>
  <div class="metric-value" style="font-size:1.4rem;">📊 Analytics</div>
  <div class="metric-sub" style="margin-top:.6rem; font-size:.9rem; line-height:1.5;">
    Interactive market dashboards — locality/sector heatmaps, price
    distributions, BHK mix, and geo maps.
  </div>
</div>
""", unsafe_allow_html=True)

    st.markdown("### ")
    st.markdown(
        "<div style='text-align:center; margin-top:1rem; color:#64748b;'>"
        "Built with ❤️ · Streamlit · scikit-learn · Plotly</div>",
        unsafe_allow_html=True,
    )
