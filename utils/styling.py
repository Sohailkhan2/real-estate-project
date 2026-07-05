"""
PropIQ visual system.

Design tokens
-------------
Background (ink)      : #0F1A2B
Surface (card)         : #16263D
Surface hover          : #1C3049
Text primary           : #EDF1F7
Text muted             : #93A3BC
Hairline               : #24354F
Brass (shared accent)  : #C9A227
Hyderabad accent (teal): #2FC7B4
Gurgaon accent (amber) : #F2A65A

Display face : "Fraunces"  (deed/ledger serif, used for the wordmark & headline)
Body face    : "Inter"
Data face    : "JetBrains Mono" (stat strip, figures)

Signature element: an animated price-trend sparkline that draws itself in the
hero on load (stroke-dashoffset), reflecting the "price ticker" nature of the
underlying data product.
"""

import streamlit as st
import pandas as pd


def inject_css(city: str = "Hyderabad"):
    accent = "#2FC7B4" if city == "Hyderabad" else "#F2A65A"
    accent_soft = "rgba(47,199,180,0.14)" if city == "Hyderabad" else "rgba(242,166,90,0.16)"

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:ital,wght@0,300;1,300&family=IBM+Plex+Serif:ital,wght@0,100;0,200;0,300;0,400;0,500;0,600;0,700;1,100;1,200;1,300;1,400;1,500;1,600;1,700&family=JetBrains+Mono:ital@0;1&family=Roboto+Slab:wght@100..900&display=swap');

        :root {{
            --bg: #0F1A2B;
            --surface: #16263D;
            --surface-hover: #1C3049;
            --text: #EDF1F7;
            --muted: #93A3BC;
            --hairline: #24354F;
            --brass: #C9A227;
            --accent: {accent};
            --accent-soft: {accent_soft};
        }}

        html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
        }}

        .stApp {{
            background:
                radial-gradient(ellipse 900px 500px at 15% -10%, var(--accent-soft), transparent 60%),
                radial-gradient(ellipse 700px 500px at 100% 0%, rgba(201,162,39,0.08), transparent 55%),
                var(--bg);
            color: var(--text);
        }}

        #MainMenu, footer, header {{visibility: hidden;}}

        /* ---------- Top nav (city switch) ---------- */
        .propiq-navbar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 14px 6px 20px 6px;
            border-bottom: 1px solid var(--hairline);
            margin-bottom: 6px;
        }}
        .propiq-wordmark-group {{
            display: flex;
            flex-direction: column;
            gap: 2px;
        }}
        .propiq-wordmark {{
            font-family: 'Fraunces', serif;
            font-size: 1.6rem;
            font-weight: 700;
            letter-spacing: 0.01em;
            line-height: 1;
            color: var(--text);
        }}
        .propiq-wordmark span {{
            color: var(--accent);
            transition: color 0.4s ease;
        }}
        .propiq-tagline {{
            font-family: 'Inter', sans-serif;
            font-size: 0.68rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            color: var(--muted);
        }}

        div[data-testid="stHorizontalBlock"] div.stButton > button {{
            background: transparent;
            border: 1px solid var(--hairline);
            color: var(--muted);
            border-radius: 999px;
            padding: 0.45rem 1.3rem;
            font-weight: 600;
            font-size: 0.92rem;
            transition: all 0.25s ease;
            width: 100%;
        }}
        div[data-testid="stHorizontalBlock"] div.stButton > button:hover {{
            border-color: var(--accent);
            color: var(--text);
            background: var(--surface-hover);
        }}
        div[data-testid="stHorizontalBlock"] div.stButton > button:focus:not(:active) {{
            border-color: var(--accent);
            color: var(--text);
        }}

        .city-pill-active button {{
            background: var(--accent) !important;
            color: #0F1A2B !important;
            border-color: var(--accent) !important;
        }}

        /* ---------- Section pills (st.radio, horizontal) ---------- */
        div[role="radiogroup"] {{
            gap: 8px;
            margin-bottom: 1.4rem;
            flex-wrap: wrap;
        }}

        /* Pill wrapper — always looks the same, checked or not. */
        div[role="radiogroup"] label {{
            background: var(--surface) !important;
            border: 1px solid var(--hairline);
            border-radius: 999px;
            padding: 0.4rem 1.1rem !important;
        }}
        div[role="radiogroup"] label:hover {{
            border-color: var(--accent);
        }}

        /* Label text always looks the same, checked or not. */
        div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] p {{
            color: var(--muted);
            font-weight: 600;
            font-size: 0.9rem;
        }}

        /* The only thing that changes on selection: the small radio circle. */
        div[role="radiogroup"] label > div:first-child {{
            border: 1.5px solid var(--muted);
        }}
        div[role="radiogroup"] label input:checked ~ div:first-child {{
            border-color: var(--accent) !important;
            background: var(--accent) !important;
        }}

        /* ---------- Widget labels (selectbox/slider/input captions) ---------- */
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label,
        .stSelectbox label, .stMultiSelect label, .stSlider label,
        .stNumberInput label, .stTextInput label, .stCheckbox label,
        .stSelectSlider label {{
            color: var(--text) !important;
            font-weight: 600 !important;
            font-size: 0.9rem !important;
        }}

        /* ---------- Select / multiselect control ---------- */
        div[data-baseweb="select"] > div {{
            background: var(--surface) !important;
            border-color: var(--hairline) !important;
            color: var(--text) !important;
            border-radius: 10px !important;
        }}
        div[data-baseweb="select"] > div:hover {{
            border-color: var(--accent) !important;
        }}
        div[data-baseweb="select"] span {{
            color: var(--text) !important;
        }}
        /* Dropdown menu popover (renders separately from the control) */
        ul[data-baseweb="menu"], div[data-baseweb="popover"] ul {{
            background: var(--surface) !important;
            border: 1px solid var(--hairline) !important;
        }}
        li[data-baseweb="menu-item"] {{
            color: var(--text) !important;
        }}
        li[data-baseweb="menu-item"]:hover, li[aria-selected="true"] {{
            background: var(--surface-hover) !important;
            color: var(--accent) !important;
        }}

        /* ---------- Number / text inputs ---------- */
        div[data-testid="stNumberInput"] input,
        div[data-testid="stTextInput"] input {{
            background: var(--surface) !important;
            border: 1px solid var(--hairline) !important;
            color: var(--text) !important;
            border-radius: 10px !important;
        }}
        div[data-testid="stNumberInput"] input:focus,
        div[data-testid="stTextInput"] input:focus {{
            border-color: var(--accent) !important;
            box-shadow: 0 0 0 1px var(--accent) !important;
        }}
        div[data-testid="stNumberInput"] button {{
            background: var(--surface) !important;
            border-color: var(--hairline) !important;
            color: var(--text) !important;
        }}

        /* ---------- Sliders (regular + select_slider) ---------- */
        div[data-testid="stSlider"] [role="slider"],
        div[data-testid="stSlider"] div[data-baseweb="slider"] div:nth-child(2) > div {{
            background: var(--accent) !important;
            border-color: var(--accent) !important;
        }}
        div[data-testid="stSlider"] div[data-baseweb="slider"] > div:first-child {{
            background: var(--hairline) !important;
        }}
        div[data-testid="stTickBar"] {{ display: none; }}

        /* ---------- Checkbox ---------- */
        div[data-testid="stCheckbox"] label span[data-testid="stMarkdownContainer"] p {{
            color: var(--text) !important;
        }}
        div[data-testid="stCheckbox"] label div[data-baseweb="checkbox"] div {{
            background: var(--surface) !important;
            border-color: var(--hairline) !important;
        }}
        div[data-testid="stCheckbox"] input:checked ~ div {{
            background: var(--accent) !important;
            border-color: var(--accent) !important;
        }}

        /* ---------- Buttons everywhere (not just the top nav) ---------- */
        .stButton > button, .stFormSubmitButton > button {{
            background: var(--surface) !important;
            border: 1px solid var(--hairline) !important;
            color: var(--text) !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            transition: all 0.2s ease;
        }}
        .stButton > button:hover, .stFormSubmitButton > button:hover {{
            border-color: var(--accent) !important;
            background: var(--surface-hover) !important;
        }}
        /* Primary buttons (Predict / Recommend / Search) get a solid accent fill */
        .stButton > button[kind="primary"],
        .stButton > button[kind="primaryFormSubmit"],
        .stFormSubmitButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primaryFormSubmit"] {{
            background: var(--accent) !important;
            border-color: var(--accent) !important;
            color: #0F1A2B !important;
        }}
        .stButton > button[kind="primary"]:hover,
        .stButton > button[kind="primaryFormSubmit"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primaryFormSubmit"]:hover {{
            filter: brightness(1.1);
            border-color: var(--accent) !important;
        }}

        /* ---------- Tabs (section switch within a city) ---------- */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 4px;
            border-bottom: 1px solid var(--hairline);
        }}
        .stTabs [data-baseweb="tab"] {{
            color: var(--muted);
            font-weight: 600;
            padding: 10px 18px;
        }}
        .stTabs [aria-selected="true"] {{
            color: var(--text) !important;
            border-bottom: 2px solid var(--accent) !important;
        }}

        @keyframes fadeUp {{
            from {{ opacity: 0; transform: translateY(16px); }}
            to   {{ opacity: 1; transform: translateY(0); }}
        }}

        /* ---------- Full-bleed photo hero ---------- */
        .hero-full {{
            position: relative;
            width: 100%;
            min-height: 560px;
            border-radius: 24px;
            overflow: hidden;
            margin-bottom: -70px;
            box-shadow: 0 30px 70px rgba(0,0,0,0.45);
        }}
        .hero-full-bg {{
            position: absolute;
            top: 0; left: 0; right: 0; bottom: 0;
            background-size: cover;
            background-position: center;
            animation: kenBurns 22s ease-in-out infinite alternate;
        }}
        @keyframes kenBurns {{
            from {{ transform: scale(1); }}
            to   {{ transform: scale(1.12); }}
        }}
        .hero-full-overlay {{
            position: absolute;
            top: 0; left: 0; right: 0; bottom: 0;
            background: linear-gradient(180deg,
                rgba(15,26,43,0.10) 0%,
                rgba(15,26,43,0.40) 45%,
                rgba(15,26,43,0.94) 100%);
        }}
        .hero-full-content {{
            position: absolute;
            left: 0;
            right: 0;
            bottom: 0;
            z-index: 2;
            padding: 3rem 3rem 6rem 3rem;
            max-width: 720px;
            animation: fadeUp 0.8s ease both;
        }}
        .hero-eyebrow {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.78rem;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            color: var(--accent);
            margin-bottom: 0.9rem;
            display: inline-block;
            border: 1px solid rgba(255,255,255,0.28);
            padding: 4px 10px;
            border-radius: 999px;
        }}
        .hero-title-full {{
            font-family: 'Fraunces', serif;
            font-size: clamp(2.4rem, 5vw, 4rem);
            line-height: 1.06;
            font-weight: 700;
            margin: 0.7rem 0 1.1rem 0;
            color: #F4F6F9;
        }}
        .hero-title-full em {{
            font-style: italic;
            color: var(--accent);
        }}
        .hero-sub-full {{
            font-size: 1.05rem;
            color: rgba(244,246,249,0.86);
            max-width: 56ch;
            line-height: 1.6;
        }}
        .hero-scroll-cue {{
            position: absolute;
            right: 1.8rem;
            bottom: 1.4rem;
            z-index: 2;
            color: rgba(255,255,255,0.65);
            font-size: 1.4rem;
            animation: bounceCue 2s ease-in-out infinite;
        }}
        @keyframes bounceCue {{
            0%, 100% {{ transform: translateY(0); opacity: 0.65; }}
            50%      {{ transform: translateY(7px); opacity: 1; }}
        }}

        /* Shown when the city photo file hasn't been added yet */
        .hero-photo-placeholder {{
            width: 100%;
            min-height: 420px;
            border-radius: 24px;
            border: 1.5px dashed var(--hairline);
            background: var(--surface);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
            padding: 2rem;
            gap: 0.5rem;
            margin-bottom: 2rem;
        }}
        .hero-photo-placeholder .ph-icon {{ font-size: 2rem; opacity: 0.6; }}
        .hero-photo-placeholder p {{
            color: var(--muted);
            font-size: 0.88rem;
            max-width: 34ch;
            margin: 0;
        }}
        .hero-photo-placeholder code {{
            color: var(--accent);
            background: rgba(255,255,255,0.06);
            padding: 2px 6px;
            border-radius: 6px;
            font-size: 0.82rem;
        }}

        /* ---------- Floating glass stat bar (overlaps the hero's bottom edge) ---------- */
        .stat-strip-glass {{
            position: relative;
            z-index: 3;
            display: flex;
            gap: 1rem;
            flex-wrap: wrap;
            padding: 0 0.4rem;
            margin-bottom: 2.6rem;
        }}
        .stat-glass-item {{
            flex: 1 1 160px;
            background: rgba(22,38,61,0.66);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(255,255,255,0.14);
            border-radius: 14px;
            padding: 1.1rem 1.3rem;
            box-shadow: 0 14px 32px rgba(0,0,0,0.3);
        }}
        .stat-glass-num {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.5rem;
            font-weight: 600;
            color: var(--accent);
        }}
        .stat-glass-label {{
            font-size: 0.8rem;
            color: rgba(244,246,249,0.75);
            margin-top: 2px;
        }}

        /* ---------- Stat strip (fallback / other pages) ---------- */
        .stat-strip {{
            display: flex;
            gap: 0;
            border-top: 1px solid var(--hairline);
            border-bottom: 1px solid var(--hairline);
            margin: 1.6rem 0 2.6rem 0;
            flex-wrap: wrap;
        }}
        .stat-item {{
            flex: 1 1 160px;
            padding: 1.1rem 1.4rem;
            border-right: 1px solid var(--hairline);
        }}
        .stat-item:last-child {{ border-right: none; }}
        .stat-num {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.5rem;
            font-weight: 600;
            color: var(--accent);
        }}
        .stat-label {{
            font-size: 0.8rem;
            color: var(--muted);
            margin-top: 2px;
        }}

        /* ---------- Feature cards ---------- */
        .section-label {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.78rem;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: var(--muted);
            margin-bottom: 0.6rem;
        }}
        .section-title {{
            font-family: 'Fraunces', serif;
            font-size: 1.7rem;
            font-weight: 600;
            margin-bottom: 1.6rem;
            color: var(--text);
        }}
        .feature-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
            gap: 1rem;
            margin-bottom: 2.5rem;
        }}
        .feature-card {{
            background: var(--surface);
            border: 1px solid var(--hairline);
            border-radius: 14px;
            padding: 1.4rem 1.3rem;
            opacity: 0;
            animation: fadeUp 0.6s ease forwards;
            transition: transform 0.25s ease, border-color 0.25s ease, background 0.25s ease;
        }}
        .feature-card:hover {{
            transform: translateY(-4px);
            border-color: var(--accent);
            background: var(--surface-hover);
        }}
        .feature-card .ic {{ font-size: 1.5rem; margin-bottom: 0.6rem; display: block; }}
        .feature-card h4 {{
            font-size: 1rem;
            margin: 0 0 0.4rem 0;
            color: var(--text);
        }}
        .feature-card p {{
            font-size: 0.87rem;
            color: var(--muted);
            line-height: 1.5;
            margin: 0;
        }}
        .feature-card:nth-child(1) {{ animation-delay: 0.05s; }}
        .feature-card:nth-child(2) {{ animation-delay: 0.12s; }}
        .feature-card:nth-child(3) {{ animation-delay: 0.19s; }}
        .feature-card:nth-child(4) {{ animation-delay: 0.26s; }}
        .feature-card:nth-child(5) {{ animation-delay: 0.33s; }}
        .feature-card:nth-child(6) {{ animation-delay: 0.40s; }}

        ::-webkit-scrollbar {{ width: 8px; }}
        ::-webkit-scrollbar-thumb {{ background: var(--hairline); border-radius: 8px; }}

        /* ---------- Page hero banners (used inside individual views) ---------- */
        .hero {{
            background: linear-gradient(135deg, var(--accent) 0%, #6366f1 100%);
            border-radius: 16px;
            padding: 1.8rem 2rem;
            margin-bottom: 1rem;
            color: #0F1A2B;
        }}
        .hero h1 {{
            font-family: 'Fraunces', serif;
            font-size: 1.9rem;
            margin: 0 0 0.4rem 0;
            color: #0F1A2B;
        }}
        .hero p {{
            font-size: 0.98rem;
            margin: 0;
            color: rgba(15,26,43,0.82);
            max-width: 68ch;
        }}

        /* ---------- Metric cards (stats used throughout view pages) ---------- */
        .metric-card {{
            background: var(--surface);
            border: 1px solid var(--hairline);
            border-radius: 12px;
            padding: 1rem 1.1rem;
        }}
        .metric-label {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: var(--muted);
        }}
        .metric-value {{
            font-family: 'Fraunces', serif;
            font-size: 1.4rem;
            font-weight: 600;
            color: var(--text);
            margin: 0.2rem 0;
        }}
        .metric-sub {{
            font-size: 0.8rem;
            color: var(--muted);
        }}

        /* ---------- Shimmer loading bar ---------- */
        .shimmer {{
            height: 6px;
            border-radius: 999px;
            background: linear-gradient(90deg, var(--hairline) 0%, var(--accent) 50%, var(--hairline) 100%);
            background-size: 200% 100%;
            animation: shimmerMove 1s linear infinite;
        }}
        @keyframes shimmerMove {{
            from {{ background-position: 200% 0; }}
            to   {{ background-position: -200% 0; }}
        }}

        /* ---------- Prediction result box ---------- */
        .result-box {{
            background: linear-gradient(135deg, var(--accent-soft), var(--surface));
            border: 1px solid var(--accent);
            border-radius: 16px;
            padding: 1.4rem 1.6rem;
            margin-top: 1rem;
            text-align: center;
        }}
        .result-box p {{
            color: var(--muted);
            margin: 0 0 0.2rem 0;
            font-size: 0.9rem;
        }}
        .result-box h2 {{
            font-family: 'Fraunces', serif;
            font-size: 2.2rem;
            color: var(--text);
            margin: 0.1rem 0;
        }}
        .result-box b {{ color: var(--accent); }}

        /* ---------- Property cards (recommendations / comparables) ---------- */
        .property-card {{
            background: var(--surface);
            border: 1px solid var(--hairline);
            border-radius: 12px;
            padding: 0.9rem 1.1rem;
            margin-bottom: 0.6rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.6rem;
            transition: border-color 0.2s ease, transform 0.2s ease;
        }}
        .property-card:hover {{
            border-color: var(--accent);
            transform: translateX(2px);
        }}
        .property-card .pc-title {{
            font-weight: 600;
            color: var(--text);
            font-size: 0.98rem;
        }}
        .property-card .pc-meta {{
            font-size: 0.82rem;
            color: var(--muted);
            margin-top: 2px;
        }}
        .property-card .pc-price {{
            font-family: 'JetBrains Mono', monospace;
            font-weight: 600;
            color: var(--accent);
            font-size: 1.05rem;
            white-space: nowrap;
        }}

        /* ---------- Widget labels (selectbox, slider, number/text input, checkbox...) ---------- */
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label {{
            color: var(--text) !important;
            font-weight: 600 !important;
            font-size: 0.92rem !important;
        }}

        /* ---------- Selectbox & multiselect ---------- */
        div[data-baseweb="select"] > div {{
            background: var(--surface) !important;
            border: 1px solid var(--hairline) !important;
            border-radius: 10px !important;
            color: var(--text) !important;
            min-height: 42px;
        }}
        div[data-baseweb="select"] * {{
            color: var(--text) !important;
        }}
        div[data-baseweb="select"] svg {{
            fill: var(--muted) !important;
        }}
        /* Multiselect chips */
        span[data-baseweb="tag"] {{
            background: var(--accent) !important;
            color: var(--bg) !important;
            border-radius: 8px !important;
        }}
        span[data-baseweb="tag"] svg {{
            fill: var(--bg) !important;
        }}
        /* Dropdown menu (renders in a portal, outside .stApp) */
        div[data-baseweb="popover"] ul,
        div[data-baseweb="menu"] {{
            background: var(--surface) !important;
            border: 1px solid var(--hairline) !important;
        }}
        div[data-baseweb="popover"] li,
        div[data-baseweb="menu"] li {{
            background: var(--surface) !important;
            color: var(--text) !important;
        }}
        div[data-baseweb="popover"] li:hover,
        div[data-baseweb="menu"] li:hover {{
            background: var(--surface-hover) !important;
        }}
        div[data-baseweb="popover"] li[aria-selected="true"] {{
            background: var(--accent-soft) !important;
            color: var(--accent) !important;
        }}

        /* ---------- Number input / text input ---------- */
        .stNumberInput input,
        .stTextInput input {{
            background: var(--surface) !important;
            border: 1px solid var(--hairline) !important;
            border-radius: 10px !important;
            color: var(--text) !important;
        }}
        .stNumberInput button {{
            background: var(--surface) !important;
            border: 1px solid var(--hairline) !important;
            color: var(--text) !important;
        }}

        /* ---------- Slider & select_slider ---------- */
        div[data-baseweb="slider"] div[role="slider"] {{
            background: var(--accent) !important;
            border-color: var(--accent) !important;
            box-shadow: 0 0 0 4px var(--accent-soft) !important;
        }}
        .stSlider [data-testid="stTickBarMin"],
        .stSlider [data-testid="stTickBarMax"] {{
            color: var(--muted) !important;
        }}
        .stSlider div[data-testid="stThumbValue"] {{
            color: var(--accent) !important;
            font-weight: 600 !important;
        }}

        /* ---------- Checkbox ---------- */
        .stCheckbox p {{
            color: var(--text) !important;
        }}
        .stCheckbox [data-baseweb="checkbox"] span[aria-checked="true"] {{
            background: var(--accent) !important;
            border-color: var(--accent) !important;
        }}

        /* ---------- Forms (e.g. the recommendation preference form) ---------- */
        div[data-testid="stForm"] {{
            background: var(--surface);
            border: 1px solid var(--hairline);
            border-radius: 16px;
            padding: 1.3rem 1.5rem 0.6rem 1.5rem;
            margin-bottom: 1rem;
        }}

        /* ---------- Buttons outside the top nav/section pills (Predict, Recommend, Search, ...) ---------- */
        div.stButton > button[kind="primary"],
        div.stFormSubmitButton > button[kind="primary"] {{
            background: var(--accent) !important;
            color: var(--bg) !important;
            border: none !important;
            border-radius: 12px !important;
            font-weight: 700 !important;
            padding: 0.7rem 1.2rem !important;
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        div.stButton > button[kind="primary"]:hover,
        div.stFormSubmitButton > button[kind="primary"]:hover {{
            transform: translateY(-1px);
            box-shadow: 0 8px 20px rgba(0,0,0,0.28);
        }}
        div.stButton > button[kind="secondary"],
        div.stFormSubmitButton > button[kind="secondary"] {{
            background: var(--surface) !important;
            color: var(--text) !important;
            border: 1px solid var(--hairline) !important;
            border-radius: 12px !important;
            font-weight: 600 !important;
            transition: border-color 0.2s ease, background 0.2s ease;
        }}
        div.stButton > button[kind="secondary"]:hover,
        div.stFormSubmitButton > button[kind="secondary"]:hover {{
            border-color: var(--accent) !important;
            background: var(--surface-hover) !important;
        }}

        /* ---------- Clickable nav/feature cards (hero CTA replacement) ---------- */
        .nav-feature-card {{
            background: var(--surface);
            border: 1px solid var(--hairline);
            border-radius: 14px;
            padding: 1.5rem 1.4rem 1.2rem 1.4rem;
            margin-bottom: 0.7rem;
            min-height: 176px;
            display: flex;
            flex-direction: column;
            opacity: 0;
            animation: fadeUp 0.6s ease forwards;
            transition: transform 0.25s ease, border-color 0.25s ease, background 0.25s ease;
        }}
        .nav-feature-card:hover {{
            transform: translateY(-4px);
            border-color: var(--accent);
            background: var(--surface-hover);
        }}
        .nav-feature-card .ic {{ font-size: 1.7rem; margin-bottom: 0.6rem; display: block; }}
        .nav-feature-card h4 {{
            font-size: 1.08rem;
            margin: 0 0 0.4rem 0;
            color: var(--text);
        }}
        .nav-feature-card p {{
            font-size: 0.87rem;
            color: var(--muted);
            line-height: 1.5;
            margin: 0;
            flex-grow: 1;
        }}
        .nav-feature-card:nth-child(1) {{ animation-delay: 0.05s; }}
        .nav-feature-card:nth-child(2) {{ animation-delay: 0.15s; }}
        .nav-feature-card:nth-child(3) {{ animation-delay: 0.25s; }}

        /* Pull the "Explore ->" button up snug against its card above */
        div[data-testid="column"] div.stButton {{
            margin-top: -0.3rem;
        }}

        /* ---------- Footer ---------- */
        .propiq-footer {{
            margin-top: 4rem;
            padding-top: 2.4rem;
            border-top: 1px solid var(--hairline);
        }}
        .footer-grid {{
            display: grid;
            grid-template-columns: 1.4fr 1fr 1fr 1fr;
            gap: 2rem;
            padding-bottom: 2rem;
        }}
        .footer-brand-wordmark {{
            font-family: 'Fraunces', serif;
            font-size: 1.3rem;
            font-weight: 700;
            color: var(--text);
            margin-bottom: 0.6rem;
        }}
        .footer-brand-wordmark span {{ color: var(--accent); }}
        .footer-brand-desc {{
            font-size: 0.85rem;
            color: var(--muted);
            line-height: 1.6;
            max-width: 34ch;
        }}
        .footer-col-label {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            color: var(--muted);
            margin-bottom: 0.9rem;
        }}
        .footer-col a, .footer-col-item {{
            display: block;
            font-size: 0.88rem;
            color: var(--text);
            text-decoration: none;
            margin-bottom: 0.55rem;
            opacity: 0.85;
            transition: opacity 0.2s ease, color 0.2s ease;
        }}
        .footer-col a:hover {{
            opacity: 1;
            color: var(--accent);
        }}
        .footer-bottom {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.6rem;
            padding: 1.2rem 0.2rem 1.6rem 0.2rem;
            border-top: 1px solid var(--hairline);
            font-size: 0.78rem;
            color: var(--muted);
        }}
        .footer-bottom .badge {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            border: 1px solid var(--hairline);
            border-radius: 999px;
            padding: 3px 10px;
            color: var(--muted);
        }}
        @media (max-width: 768px) {{
            .footer-grid {{ grid-template-columns: 1fr 1fr; }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, sub: str = "") -> str:
    """Small stat card. Usage: metric_card('Listings', f'{len(df):,}', 'real listings')."""
    return (
        f'<div class="metric-card">'
        f'<div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div>'
        f'<div class="metric-sub">{sub}</div>'
        f'</div>'
    )


def _clean(row, *candidates, default=""):
    """Return the first present, non-null value among candidate column names."""
    for col in candidates:
        try:
            v = row[col]
        except (KeyError, IndexError, TypeError):
            continue
        if v is None:
            continue
        if isinstance(v, float) and pd.isna(v):
            continue
        if isinstance(v, str) and not v.strip():
            continue
        return v
    return default


def property_card(row) -> str:
    """
    Render a single comparable / recommended listing as an HTML card.
    Accepts a pandas Series from either the Hyderabad frame (LOCALITY,
    BEDROOM_NUM, AREA_SQFT, PRICE_LAKHS, SOCIETY/BUILDING, ...) or the
    Gurgaon frame (sector, bedRoom, built_up_area, price, society, ...).
    """
    locality = _clean(row, "LOCALITY", "sector", default="—")
    name = _clean(row, "SOCIETY", "BUILDING", "society", default="")
    bhk = _clean(row, "BEDROOM_NUM", "bedRoom", default=None)
    area = _clean(row, "AREA_SQFT", "built_up_area", default=None)
    furnish = _clean(row, "FURNISH_LABEL", "furnishing_type", default="")
    ptype = _clean(row, "PROPERTY_TYPE", "property_type", default="")

    price_lakhs = _clean(row, "PRICE_LAKHS", default=None)
    price_cr = _clean(row, "price", default=None)  # Gurgaon frame already stores ₹ Cr

    if price_lakhs is not None:
        price_str = f"₹{price_lakhs/100:.2f} Cr" if price_lakhs >= 100 else f"₹{price_lakhs:.1f} L"
    elif price_cr is not None:
        price_str = f"₹{float(price_cr):.2f} Cr"
    else:
        price_str = "—"

    meta_bits = []
    if bhk not in (None, ""):
        try:
            meta_bits.append(f"{int(float(bhk))} BHK")
        except (TypeError, ValueError):
            meta_bits.append(f"{bhk} BHK")
    if area not in (None, ""):
        try:
            meta_bits.append(f"{int(float(area))} sqft")
        except (TypeError, ValueError):
            meta_bits.append(f"{area} sqft")
    if locality:
        meta_bits.append(str(locality))
    if furnish:
        meta_bits.append(str(furnish))
    if ptype:
        meta_bits.append(str(ptype))

    title = name if name else str(locality)
    meta_line = " · ".join(meta_bits)

    return (
        f'<div class="property-card">'
        f'<div><div class="pc-title">{title}</div>'
        f'<div class="pc-meta">{meta_line}</div></div>'
        f'<div class="pc-price">{price_str}</div>'
        f'</div>'
    )


def render_footer(city: str = "Hyderabad"):
    """Site-wide footer. Call once, at the bottom of app.py."""
    st.markdown(
        f"""
        <div class="propiq-footer">
          <div class="footer-grid">
            <div>
              <div class="footer-brand-wordmark">Prop<span>IQ</span></div>
              <div class="footer-brand-desc">
                AI-based real estate price prediction, analytics and
                recommendations — built on real listing data from
                Hyderabad and Gurgaon.
              </div>
            </div>
            <div class="footer-col">
              <div class="footer-col-label">Product</div>
              <span class="footer-col-item">Price Predictor</span>
              <span class="footer-col-item">Recommendations</span>
              <span class="footer-col-item">Market Analytics</span>
            </div>
            <div class="footer-col">
              <div class="footer-col-label">Cities</div>
              <span class="footer-col-item">Hyderabad</span>
              <span class="footer-col-item">Gurgaon · NCR</span>
            </div>
            <div class="footer-col">
              <div class="footer-col-label">Project</div>
              <a href="https://github.com/Sohailkhan2/" target="_blank">GitHub Repo</a>
              <span class="footer-col-item">Built with Streamlit</span>
            </div>
          </div>
          <div class="footer-bottom">
            <span>© 2026 PropIQ · Built for educational &amp; portfolio purposes</span>
            <span class="badge">Currently viewing: {city}</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )