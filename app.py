import base64
from pathlib import Path

import streamlit as st

from utils.styling import inject_css, render_footer
from views import (
    hyd_price_predictor,
    hyd_recommendations,
    hyd_analytics,
    gur_price_predictor,
    gur_recommend,
    gur_analytics,
)

ASSETS_DIR = Path(__file__).parent / "assets"

# -------------------------------------------------------
# Page Config
# -------------------------------------------------------
st.set_page_config(
    page_title="PropIQ | AI Real Estate Suite",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -------------------------------------------------------
# Session State
# -------------------------------------------------------
if "city" not in st.session_state:
    st.session_state.city = "Hyderabad"
if "section" not in st.session_state:
    st.session_state.section = "Home"

inject_css(st.session_state.city)

# -------------------------------------------------------
# Content registry — everything that differs by city lives here
# -------------------------------------------------------
CITY_DATA = {
    "Hyderabad": {
        "accent_word": "Hyderabad",
        "eyebrow": "Model · RandomForest · Test R² 0.89",
        "sub": (
            "Trained on freshly scraped housing.com listings across Hyderabad — "
            "cleaned, de-duplicated, and corrected for unit and placeholder-price "
            "errors before a single prediction is made."
        ),
        "stats": [
            ("0.89", "Test R²"),
            ("9", "Pipeline stages"),
            ("2", "Scraper stages"),
        ],
        "photo": "hero_hyderabad.jpg",
        "photo_tag": "Hyderabad",
        "photo_caption": "Hitech City to Banjara Hills — priced right, block by block.",
        "features": [
            ("🕸️", "Two-stage scraper", "Selenium + BeautifulSoup pipeline pulling live listings directly from housing.com."),
            ("🧹", "Nine-stage ML pipeline", "Cleaning, outlier treatment, imputation, feature engineering and selection, all the way to insights."),
            ("🎯", "Price prediction", "RandomForest regressor reaching a Test R² of 0.89 on real Hyderabad housing data."),
            ("✨", "Amenity & luxury scoring", "Split into amenity_score for prediction and luxury_score for analytics — no leakage between them."),
            ("💡", "Recommender system", "Society-to-society distance based recommendations tailored to Hyderabad's layout."),
            ("📊", "EDA & insights", "Interactive analytics surfacing pricing patterns and market structure across the city."),
        ],
    },
    "Gurgaon": {
        "accent_word": "Gurgaon",
        "eyebrow": "Model · RandomForest · Test R² 0.93",
        "sub": (
            "The original, most mature PropIQ pipeline — rebuilt in v2 with Haversine-based "
            "distance matrices, batch comparisons, and a tunable recommender."
        ),
        "stats": [
            ("3,329", "Listings"),
            ("627", "Societies"),
            ("101", "Sectors"),
        ],
        "photo": "hero_gurgaon.jpg",
        "photo_tag": "Gurgaon · NCR",
        "photo_caption": "From Sector 1 to Golf Course Road — every society mapped.",
        "features": [
            ("🏘️", "3,329 real listings", "Covering 627 societies across 101 sectors, with a median price of ₹1.59 Cr."),
            ("🎯", "Price prediction", "RandomForest trained on log1p price, reaching a Test R² of 0.93."),
            ("📍", "Landmark distance matrix", "Rebuilt from Haversine distances for reliable, version-independent geolocation."),
            ("💡", "Tunable recommender", "Society recommendations with adjustable weight sliders for fine-grained control."),
            ("⚖️", "Batch price comparison", "Compare multiple properties side by side in a single pass."),
            ("📊", "Market Insights", "A dedicated analytics page surfacing sector- and society-level trends."),
        ],
    },
}

SECTIONS = ["Home", "Price Predictor", "Recommendations", "Analytics"]

# Cards shown between the hero and the "What's live" grid. These replace the
# old "Predict a price" / "View analytics" CTA buttons — same destinations,
# now presented as a proper 3-card feature row (with Recommendations added).
NAV_CARDS = [
    {
        "icon": "🎯",
        "title": "Price Predictor",
        "desc": "Enter locality/sector, BHK, area and amenities to get an instant price estimate from a trained regression model.",
        "section": "Price Predictor",
        "cta": "Predict a price",
    },
    {
        "icon": "💡",
        "title": "Recommendations",
        "desc": "Get similar-property suggestions using content-based recommendations built on location and amenity similarity.",
        "section": "Recommendations",
        "cta": "See recommendations",
    },
    {
        "icon": "📊",
        "title": "Analytics",
        "desc": "Explore interactive market dashboards — price distributions, locality trends, and BHK mix at a glance.",
        "section": "Analytics",
        "cta": "View analytics",
    },
]

RENDERERS = {
    "Hyderabad": {
        "Price Predictor": hyd_price_predictor.render,
        "Recommendations": hyd_recommendations.render,
        "Analytics": hyd_analytics.render,
    },
    "Gurgaon": {
        "Price Predictor": gur_price_predictor.render,
        "Recommendations": gur_recommend.render,
        "Analytics": gur_analytics.render,
    },
}


# -------------------------------------------------------
# Top navbar — wordmark + city switch
# -------------------------------------------------------
def render_navbar():
    st.markdown(
        """
        <div class="propiq-navbar">
            <div class="propiq-wordmark-group">
                <div class="propiq-wordmark">Prop<span>IQ</span></div>
                <div class="propiq-tagline">AI-Based Real Estate Price Prediction, Analytics &amp; Recommendation System</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col_spacer = st.columns([1, 1, 4])
    with col1:
        if st.button("🏙️ Hyderabad", key="btn_hyd", use_container_width=True):
            if st.session_state.city != "Hyderabad":
                st.session_state.city = "Hyderabad"
                st.session_state.section = "Home"
                st.rerun()
    with col2:
        if st.button("🏢 Gurgaon", key="btn_gur", use_container_width=True):
            if st.session_state.city != "Gurgaon":
                st.session_state.city = "Gurgaon"
                st.session_state.section = "Home"
                st.rerun()


# -------------------------------------------------------
# Hero photo (falls back to a friendly placeholder if the file is missing)
# -------------------------------------------------------
@st.cache_data(show_spinner=False)
def _img_data_uri(filename: str) -> str | None:
    path = ASSETS_DIR / filename
    if not path.exists():
        return None
    ext = path.suffix.lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    b64 = base64.b64encode(path.read_bytes()).decode()
    return f"data:image/{mime};base64,{b64}"


def render_hero(city: str):
    data = CITY_DATA[city]
    data_uri = _img_data_uri(data["photo"])

    if data_uri:
        st.markdown(
            f"""
            <div class="hero-full">
                <div class="hero-full-bg" style="background-image:url('{data_uri}');"></div>
                <div class="hero-full-overlay"></div>
                <div class="hero-full-content">
                    <span class="hero-eyebrow">{data['eyebrow']}</span>
                    <div class="hero-title-full">Price intelligence,<br>built for <em>{data['accent_word']}</em>.</div>
                    <div class="hero-sub-full">{data['sub']}</div>
                </div>
                <div class="hero-scroll-cue">⌄</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="hero-photo-placeholder">
                <span class="ph-icon">🖼️</span>
                <p>Add a photo to light this up — drop a real estate exterior
                shot in as <code>assets/{data['photo']}</code>.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div style="margin-bottom:1.5rem;">
                <span class="hero-eyebrow">{data['eyebrow']}</span>
                <div class="hero-title-full" style="color:var(--text);">Price intelligence,<br>built for <em>{data['accent_word']}</em>.</div>
                <div class="hero-sub-full" style="color:var(--muted);">{data['sub']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Stat bar — floats over the hero's bottom edge when a photo is present
    stat_html = "".join(
        f'<div class="stat-glass-item"><div class="stat-glass-num">{num}</div>'
        f'<div class="stat-glass-label">{label}</div></div>'
        for num, label in data["stats"]
    )
    st.markdown(f'<div class="stat-strip-glass">{stat_html}</div>', unsafe_allow_html=True)


def render_nav_cards(city: str):
    """Clickable feature cards — the new home for what used to be the hero's
    'Predict a price' / 'View analytics' CTA buttons, plus a Recommendations
    card. Sits between the hero and the 'What's live for {city}' grid."""
    st.markdown('<div class="section-label">Explore</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">What you can do in {city}</div>', unsafe_allow_html=True)

    cols = st.columns(3)
    for col, card in zip(cols, NAV_CARDS):
        with col:
            st.markdown(
                f"""
                <div class="nav-feature-card">
                    <span class="ic">{card['icon']}</span>
                    <h4>{card['title']}</h4>
                    <p>{card['desc']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(
                f"{card['cta']} →",
                key=f"nav_card_{card['section'].replace(' ', '_')}",
                use_container_width=True,
                type="primary",
            ):
                st.session_state.section = card["section"]
                st.rerun()


def render_features(city: str):
    data = CITY_DATA[city]
    st.markdown('<div class="section-label">Completed</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">What\'s live for {city}</div>', unsafe_allow_html=True)

    cards_html = "".join(
        f'<div class="feature-card"><span class="ic">{icon}</span>'
        f'<h4>{title}</h4><p>{desc}</p></div>'
        for icon, title, desc in data["features"]
    )
    st.markdown(f'<div class="feature-grid">{cards_html}</div>', unsafe_allow_html=True)


# -------------------------------------------------------
# Layout
# -------------------------------------------------------
render_navbar()

# Section switcher — a radio styled as pills, so it (unlike st.tabs) can be
# driven programmatically from the hero CTA buttons above.
section = st.radio(
    "Section",
    SECTIONS,
    index=SECTIONS.index(st.session_state.section),
    horizontal=True,
    label_visibility="collapsed",
    key="section_radio",
)
if section != st.session_state.section:
    st.session_state.section = section

st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

if st.session_state.section == "Home":
    render_hero(st.session_state.city)
    render_nav_cards(st.session_state.city)
    render_features(st.session_state.city)
else:
    RENDERERS[st.session_state.city][st.session_state.section]()

render_footer(st.session_state.city)