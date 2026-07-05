# 🏠 PropIQ — Multi-City Real Estate AI Suite

A single Streamlit app covering **Hyderabad** and **Gurgaon** real estate,
with price prediction, recommendations and market analytics for each city.
A sidebar city switcher swaps the whole navigation between the two cities.

## ✨ Features

**Sidebar**
- 🏠 **Home** — always visible, gives an overview of both cities with quick
  links to jump into either one.
- 🌆 **City switcher** — a radio button (Hyderabad / Gurgaon). Changing it
  swaps the page list below it between the two city-specific suites.

**Hyderabad suite**
1. 🎯 **Price Predictor** — Gradient-Boosting model (R² ≈ 0.69) trained on
   ~6,900 cleaned Magicbricks-style listings.
2. 💡 **Recommendations** — content-based recommender (cosine similarity on
   scaled numerics + one-hot categoricals + TF-IDF amenities).
3. 📊 **Analytics** — locality rankings, BHK mix, price-vs-area scatter,
   furnishing/age influence, locality×BHK ₹/sqft heatmap.

**Gurgaon suite**
1. 🎯 **Price Predictor** — RandomForest model trained on 3,554 listings
   across 100+ sectors.
2. 💡 **Recommend Apartments** — radius-based nearby-society search plus a
   cosine-similarity recommender over 246 societies.
3. 📊 **Analytics** — sector price geomap, amenities wordcloud, area vs
   price, BHK pie chart, BHK price-range boxplot, price distribution by
   property type.

## 📁 Project structure
```
propiq/
├── app.py                          ← entrypoint / navigation controller
├── requirements.txt
├── train_model.py                  ← Hyderabad training pipeline (run once)
├── data/
│   ├── hyderabad.csv                    ← raw Hyderabad upload
│   ├── hyderabad_clean.csv              ← cleaned Hyderabad data (produced by preprocessing)
│   ├── data_viz1.csv                    ← Gurgaon analytics dataset
│   ├── feature_text.pkl                 ← Gurgaon amenities text (wordcloud)
│   ├── location_distance.pkl            ← Gurgaon society-to-society distances
│   └── cosine_sim1/2/3.pkl              ← Gurgaon recommender similarity matrices
├── models/
│   ├── price_model.pkl / model_meta.json   ← Hyderabad model + metrics/dropdowns
│   └── df.pkl / pipeline.pkl                ← Gurgaon reference data + trained pipeline
├── utils/
│   ├── styling.py               ← shared CSS + card helpers (both cities)
│   ├── preprocessing.py         ← Hyderabad cleaning & feature engineering
│   └── recommender.py           ← Hyderabad content-based recommender class
└── views/
    ├── home.py                       ← landing page (both cities)
    ├── hyd_price_predictor.py
    ├── hyd_recommendations.py
    ├── hyd_analytics.py
    ├── gur_price_predictor.py
    ├── gur_recommend.py
    └── gur_analytics.py
```

## 🚀 Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

The Gurgaon model/data files (`models/df.pkl`, `models/pipeline.pkl`,
`data/data_viz1.csv`, `data/location_distance.pkl`, `data/cosine_sim*.pkl`,
`data/feature_text.pkl`) are already trained/bundled — no extra step needed.

For Hyderabad, `models/price_model.pkl`, `models/model_meta.json` and
`data/hyderabad_clean.csv` are already bundled too. If you want to
regenerate them from `data/hyderabad.csv`, run:
```bash
python train_model.py
```

## 🔧 What was fixed in this rebuild
- Unified two previously separate mini-apps into one Streamlit app with a
  **single entrypoint** (`app.py`) using `st.navigation`, so the sidebar page
  list actually changes based on the selected city (Home is always visible;
  Hyderabad/Gurgaon pages appear/disappear based on the radio selection).
- Fixed the Gurgaon pages, which pointed at the wrong paths (`datasets/…`,
  root-level `df.pkl`/`pipeline.pkl`) — now correctly read from `data/` and
  `models/`.
- Removed a stray top-level function call left in the Gurgaon recommender
  page that ran on every page load for no reason.
- Replaced the deprecated `seaborn.distplot` with `seaborn.kdeplot`.
- Made the Gurgaon amenities wordcloud degrade gracefully (shows an info
  message instead of crashing) if the `wordcloud` package isn't installed.
- Fixed a `None`/`NaN`-is-truthy bug in the property-card title and listing
  labels (`x or y or z` treats `float('nan')` as truthy, so a missing
  `SOCIETY` value was never falling back to `BUILDING`/`PROPERTY_TYPE`).
- Added empty-dataframe guards to the Hyderabad analytics page so an
  aggressive filter combination shows a friendly warning instead of
  crashing on an empty selection.
- Silenced an sklearn "X does not have valid feature names" warning in the
  Hyderabad recommender by passing DataFrames (not bare lists) into
  `transform()`.
- Replaced the deprecated `use_container_width=True` argument everywhere
  with the current `width="stretch"` API.
- Added `matplotlib`, `seaborn`, and `wordcloud` to `requirements.txt`
  (used by the Gurgaon analytics page but previously missing).

## 🧪 Hyderabad ML pipeline details
| Step | What happens |
|------|--------------|
| Parse `location` JSON | Extract `LOCALITY / SOCIETY / BUILDING` |
| Canonicalise localities | KPHB / Kukatpally → `KPHB Colony`, `Hi Tech City` → `Hitech City`, etc. |
| Compute `PRICE_LAKHS` | Mean of `MIN_PRICE` and `MAX_PRICE`, converted to lakhs |
| Parse `AREA` string | `"1350 sq.ft."` → 1350; sq.m. auto-converted to sqft |
| Compute `PPS` | Prefer `PRICE_PER_UNIT_AREA`; fallback = price / area |
| Map codes → labels | Furnishing, facing, age, transaction |
| Amenities parsing | Numeric codes → `Lift, Pool, Gym, …` (TF-IDF later) |
| Feature engineering | `AREA_PER_BHK`, `FLOOR_RATIO`, `IS_PREMIUM`, verified flag |
| Outlier removal | Price ∈ [₹5L, ₹50Cr], Area ∈ [100, 20000] sqft, PPS ∈ [500, 60000] |
| Encode & train | ColumnTransformer + GradientBoostingRegressor on `log1p(PRICE_LAKHS)` |
| Compare | Ridge vs RandomForest vs GBM (5-fold CV) — GBM wins |
| Persist | `joblib.dump` full pipeline (transformer + model) |

**Hold-out results** (20% test): R² = 0.69 · MAE = 32.8 L · RMSE = 107 L

## 🎨 UI
- Dark gradient theme, glass-morphism cards, floatIn / pulse / shimmer animations
- Plotly charts on transparent backgrounds
- Property cards with match-% badge, price gradient text, hover-shift
