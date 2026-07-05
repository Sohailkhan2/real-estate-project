"""
End-to-end training pipeline: clean data -> feature encoding -> model -> pickle.

Trains a Gradient-Boosting regressor on log(price) using a
ColumnTransformer + Pipeline, evaluated with 5-fold CV.

Run:  python train_model.py
Output:
    models/price_model.pkl      – full sklearn Pipeline
    models/model_meta.json      – training metrics, feature lists
"""

import os
import json
import warnings
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

from utils.preprocessing import build_clean_dataset

warnings.filterwarnings("ignore")

MODEL_DIR  = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "price_model.pkl")
META_PATH  = os.path.join(MODEL_DIR, "model_meta.json")

NUM_COLS = ["BEDROOM_NUM", "BALCONY_NUM", "AREA_SQFT", "AREA_PER_BHK",
            "FLOOR_NUM_CLEAN", "TOTAL_FLOOR", "FLOOR_RATIO",
            "AMENITY_COUNT", "VERIFIED_FLAG", "IS_PREMIUM"]

CAT_COLS = ["PROPERTY_TYPE", "CITY", "LOCALITY",
            "FURNISH_LABEL", "FACING_LABEL", "AGE_LABEL", "TRANSACT_LABEL"]

TARGET   = "PRICE_LAKHS"


def _build_pipeline():
    pre = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUM_COLS),
            ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=5),
             CAT_COLS),
        ],
        remainder="drop",
    )
    model = GradientBoostingRegressor(
        n_estimators=450, max_depth=5, learning_rate=0.05,
        subsample=0.9, random_state=42
    )
    return Pipeline([("prep", pre), ("model", model)])


def train():
    print("▶  Loading & preprocessing…")
    df = build_clean_dataset(save=True)
    print(f"   {len(df):,} rows after cleaning")

    X = df[NUM_COLS + CAT_COLS]
    y = np.log1p(df[TARGET])         # log-transform for stability

    # ---------------- Baseline comparison ----------------
    print("\n▶  Comparing candidate models (5-fold CV, negRMSE on log-price)")
    candidates = {
        "Ridge":         Ridge(alpha=1.0),
        "RandomForest":  RandomForestRegressor(n_estimators=200,
                                               max_depth=18, n_jobs=-1,
                                               random_state=42),
        "GBM":           GradientBoostingRegressor(n_estimators=450,
                                                   max_depth=5,
                                                   learning_rate=0.05,
                                                   subsample=0.9,
                                                   random_state=42),
    }
    pre = ColumnTransformer([
        ("num", StandardScaler(), NUM_COLS),
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=5), CAT_COLS),
    ])
    cv_scores = {}
    for name, mdl in candidates.items():
        pipe = Pipeline([("prep", pre), ("model", mdl)])
        score = -cross_val_score(pipe, X, y, cv=5,
                                 scoring="neg_root_mean_squared_error",
                                 n_jobs=-1).mean()
        cv_scores[name] = float(score)
        print(f"   {name:<14s} RMSE(log) = {score:.4f}")

    best_name = min(cv_scores, key=cv_scores.get)
    print(f"\n▶  Best model: {best_name}")

    # ---------------- Final fit on 80/20 split ----------------
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
    pipe = _build_pipeline()
    pipe.fit(X_tr, y_tr)

    pred_te   = np.expm1(pipe.predict(X_te))
    truth_te  = np.expm1(y_te)
    r2  = r2_score(truth_te, pred_te)
    mae = mean_absolute_error(truth_te, pred_te)
    rmse = np.sqrt(mean_squared_error(truth_te, pred_te))

    print(f"\n▶  Hold-out metrics (₹ lakhs):")
    print(f"   R²   = {r2:.4f}")
    print(f"   MAE  = {mae:.2f} L")
    print(f"   RMSE = {rmse:.2f} L")

    # ---------------- Persist ----------------
    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(pipe, MODEL_PATH)

    localities = sorted(df["LOCALITY"].dropna().unique().tolist())
    meta = {
        "cv_scores_log_rmse": cv_scores,
        "best_model":         best_name,
        "test_r2":            r2,
        "test_mae_lakhs":     mae,
        "test_rmse_lakhs":    rmse,
        "num_cols":           NUM_COLS,
        "cat_cols":           CAT_COLS,
        "localities":         localities,
        "property_types":     sorted(df["PROPERTY_TYPE"].unique().tolist()),
        "furnish_options":    sorted(df["FURNISH_LABEL"].unique().tolist()),
        "facing_options":     sorted(df["FACING_LABEL"].unique().tolist()),
        "age_options":        sorted(df["AGE_LABEL"].unique().tolist()),
        "transact_options":   sorted(df["TRANSACT_LABEL"].unique().tolist()),
        "n_train":            int(len(X_tr)),
        "n_test":             int(len(X_te)),
    }
    with open(META_PATH, "w") as fp:
        json.dump(meta, fp, indent=2)

    print(f"\n✔ Saved model  → {MODEL_PATH}")
    print(f"✔ Saved meta   → {META_PATH}")


if __name__ == "__main__":
    train()
