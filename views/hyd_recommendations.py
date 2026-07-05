"""
💡 Hyderabad — Recommendations page (content-based recommender).
"""
import time

import pandas as pd
import streamlit as st

from utils.styling import property_card
from utils.recommender import PropertyRecommender


@st.cache_resource(show_spinner=False)
def _load_recommender():
    return PropertyRecommender()


@st.cache_data(show_spinner=False)
def _load_df():
    return pd.read_csv("data/hyderabad_clean.csv")


def render():
    rec = _load_recommender()
    df = _load_df()

    st.markdown(
        """
<div class="hero" style="background: linear-gradient(135deg,#ec4899 0%,#8b5cf6 50%,#6366f1 100%);">
  <h1>💡 Hyderabad — Smart Recommendations</h1>
  <p>Describe what you want — our content-based engine finds the most similar real listings
     from our clean database of {n:,} properties.</p>
</div>
""".format(n=len(df)),
        unsafe_allow_html=True,
    )

    st.markdown("### ")

    tab1, tab2 = st.tabs(["🎯 Find by preference", "🏘️ Similar to an existing listing"])

    with tab1:
        with st.form("hyd_pref_form"):
            c1, c2, c3 = st.columns(3)
            localities = sorted(df["LOCALITY"].dropna().unique().tolist())
            prop_types = sorted(df["PROPERTY_TYPE"].dropna().unique().tolist())
            furn_opts = sorted(df["FURNISH_LABEL"].dropna().unique().tolist())
            age_opts = sorted(df["AGE_LABEL"].dropna().unique().tolist())

            locality = c1.selectbox("📍 Locality", localities,
                                     index=localities.index("Kondapur") if "Kondapur" in localities else 0)
            prop_type = c2.selectbox("🏗 Property type", prop_types,
                                      index=prop_types.index("Residential Apartment")
                                      if "Residential Apartment" in prop_types else 0)
            bhk = c3.select_slider("🛏 BHK", options=[1, 2, 3, 4, 5, 6], value=3)

            c4, c5, c6 = st.columns(3)
            budget = c4.slider("💰 Budget (₹ Lakhs)", 5, 1000, (60, 150))
            area = c5.slider("📐 Preferred area (sqft)", 300, 8000, 1500, step=50)
            furn = c6.selectbox("🛋 Furnishing", furn_opts, index=0)

            c7, c8 = st.columns(2)
            age = c7.selectbox("🗓 Age", age_opts, index=0)
            k = c8.slider("How many suggestions", 3, 12, 6)

            submitted = st.form_submit_button("✨  Find matches", width="stretch")

        if submitted:
            ph = st.empty()
            ph.markdown('<div class="shimmer"></div>', unsafe_allow_html=True)
            time.sleep(0.4)
            ph.empty()

            budget_mid = (budget[0] + budget[1]) / 2
            results = rec.recommend_by_query({
                "locality": locality,
                "property_type": prop_type,
                "bhk": bhk,
                "budget_lakhs": budget_mid,
                "area_sqft": area,
                "furnish": furn,
                "age": age,
            }, k=k)

            results = results[(results["PRICE_LAKHS"] >= budget[0] * 0.7) &
                               (results["PRICE_LAKHS"] <= budget[1] * 1.4)]
            if len(results) == 0:
                st.warning("No exact matches in the budget window — try widening the range.")
            else:
                st.markdown(f"#### 🎁  Found **{len(results)}** matches")
                for _, r in results.iterrows():
                    st.markdown(property_card(r), unsafe_allow_html=True)

    with tab2:
        st.markdown("#### Pick any listing and see the 6 most similar ones")

        df_disp = df.copy()
        def _label(r):
            name = r["SOCIETY"] if pd.notna(r["SOCIETY"]) else (r["BUILDING"] if pd.notna(r["BUILDING"]) else "")
            return (f"{r['LOCALITY']} · {int(r['BEDROOM_NUM'])}BHK · "
                    f"{int(r['AREA_SQFT'])}sqft · ₹{r['PRICE_LAKHS']:.1f}L · {name}")

        df_disp["label"] = df_disp.apply(_label, axis=1)
        idx = st.selectbox("Choose a reference property",
                            options=df_disp.index,
                            format_func=lambda i: df_disp.loc[i, "label"])

        if st.button("🔗  Show similar properties", width="stretch", key="hyd_similar_btn"):
            st.markdown("##### Reference property")
            st.markdown(property_card(df.iloc[idx]), unsafe_allow_html=True)

            st.markdown("##### Most similar")
            sims = rec.recommend_by_index(idx, k=6)
            for _, r in sims.iterrows():
                st.markdown(property_card(r), unsafe_allow_html=True)
