"""
💡 Gurgaon — Recommend Apartments page (location-radius search +
content-based cosine-similarity recommender).
"""
import pickle

import pandas as pd
import streamlit as st


@st.cache_resource(show_spinner=False)
def _load_location_df():
    return pd.read_pickle("data/location_distance.pkl")


@st.cache_resource(show_spinner=False)
def _load_cosine_sims():
    sims = []
    for name in ("cosine_sim1", "cosine_sim2", "cosine_sim3"):
        with open(f"data/{name}.pkl", "rb") as f:
            sims.append(pickle.load(f))
    return sims


def _recommend_properties_with_scores(location_df, cosine_sim1, cosine_sim2, cosine_sim3,
                                       property_name, top_n=5):
    cosine_sim_matrix = 0.5 * cosine_sim1 + 0.8 * cosine_sim2 + 1 * cosine_sim3

    sim_scores = list(enumerate(cosine_sim_matrix[location_df.index.get_loc(property_name)]))
    sorted_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    top_indices = [i[0] for i in sorted_scores[1:top_n + 1]]
    top_scores = [i[1] for i in sorted_scores[1:top_n + 1]]
    top_properties = location_df.index[top_indices].tolist()

    return pd.DataFrame({"PropertyName": top_properties, "SimilarityScore": top_scores})


def render():
    location_df = _load_location_df()
    cosine_sim1, cosine_sim2, cosine_sim3 = _load_cosine_sims()

    st.markdown(
        """
<div class="hero" style="background: linear-gradient(135deg,#ec4899 0%,#8b5cf6 50%,#6366f1 100%);">
  <h1>💡 Gurgaon — Recommend Apartments</h1>
  <p>Search nearby societies within a radius, or find the most similar
     properties to a chosen apartment using a content-based recommender.</p>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown("### ")
    st.markdown("#### 📍 Select location and radius")

    c1, c2 = st.columns([2, 1])
    selected_location = c1.selectbox("Location", sorted(location_df.columns.to_list()))
    radius = c2.number_input("Radius in Kms", min_value=0.0, value=2.0, step=0.5)

    if st.button("🔍  Search nearby", width="stretch", key="gur_radius_search"):
        result_ser = location_df[location_df[selected_location] < radius * 1000][selected_location].sort_values()
        if result_ser.empty:
            st.warning(f"No societies found within {radius:g} km of {selected_location}. Try a larger radius.")
        else:
            st.markdown(f"##### 🏘️ {len(result_ser)} societies within {radius:g} km")
            for key, value in result_ser.items():
                st.markdown(f"- **{key}** — {round(value/1000, 2)} km")

    st.markdown("### ")
    st.markdown("#### 🏢 Recommend similar apartments")

    selected_apartment = st.selectbox("Select an apartment", sorted(location_df.index.to_list()))

    if st.button("✨  Recommend", width="stretch", type="primary", key="gur_recommend_btn"):
        recommendation_df = _recommend_properties_with_scores(
            location_df, cosine_sim1, cosine_sim2, cosine_sim3, selected_apartment
        )
        st.markdown(f"##### Properties most similar to **{selected_apartment}**")
        st.dataframe(recommendation_df, width="stretch", hide_index=True)
