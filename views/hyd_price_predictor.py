"""
🎯 Hyderabad — Price Predictor page (real ML inference).
"""
import json
import time

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from utils.styling import property_card
from utils.charts import palette, theme_fig, show_chart


@st.cache_resource(show_spinner=False)
def _load_model():
    return joblib.load("models/price_model.pkl")


@st.cache_data(show_spinner=False)
def _load_meta():
    with open("models/model_meta.json") as fp:
        return json.load(fp)


@st.cache_data(show_spinner=False)
def _load_df():
    return pd.read_csv("data/hyderabad_clean.csv")


def render():
    model = _load_model()
    meta = _load_meta()
    df = _load_df()
    pal = palette("Hyderabad")

    st.markdown(
        """
<div class="hero">
  <h1>🎯 Hyderabad — Price Predictor</h1>
  <p>Estimate the fair market price of any Hyderabad / Secunderabad property in seconds.
     Trained on {n:,} listings — R² = {r2:.1%}</p>
</div>
""".format(n=meta["n_train"] + meta["n_test"], r2=meta["test_r2"]),
        unsafe_allow_html=True,
    )

    st.markdown("### ")

    col1, col2 = st.columns([1.1, 1])

    with col1:
        st.markdown("#### 🏗️  Property details")

        prop_types = meta["property_types"]
        localities = meta["localities"]

        default_loc = "Kondapur" if "Kondapur" in localities else localities[0]

        c1, c2 = st.columns(2)
        property_type = c1.selectbox(
            "Property type", prop_types,
            index=prop_types.index("Residential Apartment") if "Residential Apartment" in prop_types else 0,
        )
        city = c2.selectbox("City", sorted(df["CITY"].unique()), index=0)

        locality = st.selectbox(
            "📍 Locality  (KPHB, Kondapur, Hitech City, Tolichowki, …)",
            localities, index=localities.index(default_loc),
        )

        c3, c4, c5 = st.columns(3)
        bhk = c3.select_slider("🛏 BHK", options=[1, 2, 3, 4, 5, 6, 7, 8], value=3)
        balcony = c4.select_slider("🌇 Balconies", options=[0, 1, 2, 3, 4], value=1)
        amenities = c5.slider("✨ Amenity count", 0, 20, 6)

        c6, c7 = st.columns(2)
        area_sqft = c6.number_input("📐 Built-up Area (sqft)", 200, 15000, 1500, step=50)
        floor_num = c7.slider("🏢 Floor", 0, 40, 3)
        total_flr = c7.slider("🏢 Total floors", 1, 50, 12)

        c8, c9, c10 = st.columns(3)
        furnish = c8.selectbox("🛋 Furnishing", meta["furnish_options"], index=0)
        facing = c9.selectbox("🧭 Facing", meta["facing_options"], index=0)
        age = c10.selectbox("🗓 Age", meta["age_options"], index=0)

        c11, c12 = st.columns(2)
        transact = c11.selectbox("📄 Transaction", meta["transact_options"], index=0)
        verified = c12.checkbox("✅ Verified listing", value=True)

        predict = st.button("🔮  Predict Price", width="stretch", type="primary", key="hyd_predict_btn")

    with col2:
        st.markdown("#### 📊 Market context")
        ctx = df[df["LOCALITY"] == locality]
        if len(ctx) >= 5:
            med_price = ctx["PRICE_LAKHS"].median()
            med_pps = ctx["PPS"].median()
            st.markdown(f"""
<div class="metric-card">
  <div class="metric-label">Median price in {locality}</div>
  <div class="metric-value">{'₹%.2f Cr' % (med_price/100) if med_price>=100 else '₹%.1f L' % med_price}</div>
  <div class="metric-sub">based on {len(ctx)} listings</div>
</div>
""", unsafe_allow_html=True)
            st.markdown(f"""
<div class="metric-card" style="margin-top:.8rem;">
  <div class="metric-label">Median ₹/sqft</div>
  <div class="metric-value">₹{int(med_pps):,}</div>
  <div class="metric-sub">locality benchmark</div>
</div>
""", unsafe_allow_html=True)

            fig = px.histogram(
                ctx, x="PRICE_LAKHS", nbins=25,
                color_discrete_sequence=[pal["accent"]],
            )
            fig.update_traces(
                marker_line_width=0,
                hovertemplate="₹%{x:.0f}–%{x:.0f} L<br>%{y} listings<extra></extra>",
            )
            fig.add_vline(
                x=med_price, line_dash="dash", line_color="#C9A227",
                annotation_text="median", annotation_font_color="#C9A227",
            )
            theme_fig(fig, height=280, title=f"Price distribution — {locality}")
            fig.update_xaxes(title="Price (₹ Lakhs)")
            fig.update_yaxes(title="Listings")
            show_chart(fig, key="hyd_locality_hist")
        else:
            st.info(f"Only {len(ctx)} listings for {locality}. Predictions still work but market context is thin.")

    if predict:
        ph = st.empty()
        ph.markdown('<div class="shimmer"></div>', unsafe_allow_html=True)
        time.sleep(0.4)
        ph.empty()

        row = pd.DataFrame([{
            "BEDROOM_NUM": bhk,
            "BALCONY_NUM": balcony,
            "AREA_SQFT": area_sqft,
            "AREA_PER_BHK": area_sqft / max(bhk, 1),
            "FLOOR_NUM_CLEAN": floor_num,
            "TOTAL_FLOOR": total_flr,
            "FLOOR_RATIO": floor_num / max(total_flr, 1),
            "AMENITY_COUNT": amenities,
            "VERIFIED_FLAG": int(verified),
            "IS_PREMIUM": 1 if locality in
                ["Jubilee Hills", "Banjara Hills", "Hitech City", "Gachibowli",
                 "Financial District", "Madhapur", "Kokapet", "Nanakramguda"] else 0,
            "PROPERTY_TYPE": property_type,
            "CITY": city,
            "LOCALITY": locality,
            "FURNISH_LABEL": furnish,
            "FACING_LABEL": facing,
            "AGE_LABEL": age,
            "TRANSACT_LABEL": transact,
        }])

        pred_log = model.predict(row)[0]
        pred = float(np.expm1(pred_log))
        rmse_log = 0.41
        lo = float(np.expm1(pred_log - rmse_log))
        hi = float(np.expm1(pred_log + rmse_log))

        fmt = lambda v: f"₹{v/100:.2f} Cr" if v >= 100 else f"₹{v:.1f} L"

        st.markdown(f"""
<div class="result-box">
  <p>Estimated fair market price</p>
  <h2>{fmt(pred)}</h2>
  <p>Confidence range: <b>{fmt(lo)}</b> – <b>{fmt(hi)}</b></p>
  <p style="margin-top:.6rem; font-size:.85rem; opacity:.85;">
     ≈ ₹{int(pred*1e5/area_sqft):,}/sqft &nbsp;·&nbsp; {bhk} BHK &nbsp;·&nbsp; {area_sqft} sqft &nbsp;·&nbsp; {locality}
  </p>
</div>
""", unsafe_allow_html=True)

        st.markdown("### ")
        st.markdown("#### 🔍 Comparable real listings")

        comp = df[(df["LOCALITY"] == locality) & (df["BEDROOM_NUM"] == bhk)]
        if len(comp) < 3:
            comp = df[df["LOCALITY"] == locality]
        if len(comp) < 3:
            comp = df[df["BEDROOM_NUM"] == bhk]

        comp = comp.assign(diff=(comp["PRICE_LAKHS"] - pred).abs()).sort_values("diff").head(5)
        for _, r in comp.iterrows():
            st.markdown(property_card(r), unsafe_allow_html=True)