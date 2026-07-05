"""
🎯 Gurgaon — Price Predictor page (real ML inference).
"""
import pickle
import time

import numpy as np
import pandas as pd
import streamlit as st


@st.cache_resource(show_spinner=False)
def _load_df():
    with open("models/df.pkl", "rb") as f:
        return pickle.load(f)


@st.cache_resource(show_spinner=False)
def _load_pipeline():
    with open("models/pipeline.pkl", "rb") as f:
        return pickle.load(f)


def render():
    df = _load_df()
    pipeline = _load_pipeline()

    st.markdown(
        """
<div class="hero">
  <h1>🎯 Gurgaon — Price Predictor</h1>
  <p>Estimate the fair market price of any Gurgaon flat or house in seconds —
     trained on {n:,} real listings across {s} sectors.</p>
</div>
""".format(n=len(df), s=df["sector"].nunique()),
        unsafe_allow_html=True,
    )

    st.markdown("### ")
    st.markdown("#### 🏗️  Enter your inputs")

    c1, c2 = st.columns(2)
    property_type = c1.selectbox("Property Type", ["flat", "house"])
    sector = c2.selectbox("Sector", sorted(df["sector"].unique().tolist()))

    c3, c4, c5 = st.columns(3)
    bedrooms = float(c3.selectbox("Number of Bedrooms", sorted(df["bedRoom"].unique().tolist())))
    bathroom = float(c4.selectbox("Number of Bathrooms", sorted(df["bathroom"].unique().tolist())))
    balcony = c5.selectbox("Balconies", sorted(df["balcony"].unique().tolist()))

    c6, c7 = st.columns(2)
    property_age = c6.selectbox("Property Age", sorted(df["agePossession"].unique().tolist()))
    built_up_area = float(c7.number_input("Built Up Area (sqft)", min_value=100.0, value=1000.0, step=50.0))

    c8, c9 = st.columns(2)
    servant_room = float(c8.selectbox("Servant Room", [0.0, 1.0]))
    store_room = float(c9.selectbox("Store Room", [0.0, 1.0]))

    c10, c11, c12 = st.columns(3)
    furnishing_type = c10.selectbox("Furnishing Type", sorted(df["furnishing_type"].unique().tolist()))
    luxury_category = c11.selectbox("Luxury Category", sorted(df["luxury_category"].unique().tolist()))
    floor_category = c12.selectbox("Floor Category", sorted(df["floor_category"].unique().tolist()))

    predict = st.button("🔮  Predict Price", width="stretch", type="primary", key="gur_predict_btn")

    if predict:
        ph = st.empty()
        ph.markdown('<div class="shimmer"></div>', unsafe_allow_html=True)
        time.sleep(0.4)
        ph.empty()

        data = [[property_type, sector, bedrooms, bathroom, balcony, property_age,
                 built_up_area, servant_room, store_room, furnishing_type,
                 luxury_category, floor_category]]
        columns = ["property_type", "sector", "bedRoom", "bathroom", "balcony",
                   "agePossession", "built_up_area", "servant room", "store room",
                   "furnishing_type", "luxury_category", "floor_category"]
        one_df = pd.DataFrame(data, columns=columns)

        base_price = float(np.expm1(pipeline.predict(one_df))[0])
        low = max(base_price - 0.22, 0.01)
        high = base_price + 0.22

        st.markdown(f"""
<div class="result-box">
  <p>Estimated fair market price</p>
  <h2>₹{base_price:.2f} Cr</h2>
  <p>Confidence range: <b>₹{low:.2f} Cr</b> – <b>₹{high:.2f} Cr</b></p>
  <p style="margin-top:.6rem; font-size:.85rem; opacity:.85;">
     {int(bedrooms)} BHK &nbsp;·&nbsp; {int(built_up_area)} sqft &nbsp;·&nbsp; {sector.title()}
  </p>
</div>
""", unsafe_allow_html=True)
