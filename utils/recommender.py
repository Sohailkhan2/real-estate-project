"""
Content-based property recommender.

Cosine similarity on a combined feature matrix built from:
   • Numeric (scaled): area, bhk, price, PPS
   • Categorical one-hots: locality, furnishing, property_type, age
   • Amenities TF-IDF
"""

import os
import numpy as np
import pandas as pd
from scipy.sparse import hstack, csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics.pairwise import cosine_similarity


CLEAN_PATH = os.path.join("data", "hyderabad_clean.csv")


class PropertyRecommender:
    """Load once, then call `.recommend(...)` many times."""

    def __init__(self, csv_path: str = CLEAN_PATH):
        self.df = pd.read_csv(csv_path)
        self.df["AMENITY_STR"] = self.df["AMENITY_STR"].fillna("")
        self._build_matrix()

    # ---------------- Internal ----------------
    def _build_matrix(self):
        num_cols = ["BEDROOM_NUM", "AREA_SQFT", "PRICE_LAKHS", "PPS",
                    "AMENITY_COUNT", "IS_PREMIUM"]
        cat_cols = ["PROPERTY_TYPE", "LOCALITY",
                    "FURNISH_LABEL", "AGE_LABEL", "FACING_LABEL"]

        self.scaler = StandardScaler()
        num_mat = self.scaler.fit_transform(self.df[num_cols].fillna(0))

        self.ohe = OneHotEncoder(handle_unknown="ignore", min_frequency=3)
        cat_mat = self.ohe.fit_transform(self.df[cat_cols].fillna("Unknown"))

        self.tfidf = TfidfVectorizer(token_pattern=r"[A-Za-z\-]+")
        amenity_mat = self.tfidf.fit_transform(self.df["AMENITY_STR"])

        self.matrix = hstack([csr_matrix(num_mat) * 1.4,
                              cat_mat * 1.8,
                              amenity_mat * 0.8]).tocsr()

    # ---------------- Public API ----------------
    def recommend_by_index(self, idx: int, k: int = 6) -> pd.DataFrame:
        sims = cosine_similarity(self.matrix[idx], self.matrix).ravel()
        sims[idx] = -1
        top = sims.argsort()[::-1][:k]
        out = self.df.iloc[top].copy()
        out["SIMILARITY"] = sims[top]
        return out

    def recommend_by_query(self, query: dict, k: int = 6) -> pd.DataFrame:
        """
        Query dict may contain:
          locality, property_type, bhk, budget_lakhs, area_sqft,
          furnish, age.
        Returns top-k similar listings.
        """
        # Build a pseudo-row matching original schema
        row = {
            "BEDROOM_NUM":   query.get("bhk", 2),
            "AREA_SQFT":     query.get("area_sqft", 1200),
            "PRICE_LAKHS":   query.get("budget_lakhs", 80),
            "PPS":           (query.get("budget_lakhs", 80) * 1e5) /
                             max(query.get("area_sqft", 1200), 1),
            "AMENITY_COUNT": query.get("amenity_count", 6),
            "IS_PREMIUM":    1 if query.get("locality") in
                              ["Jubilee Hills", "Banjara Hills", "Hitech City",
                               "Gachibowli", "Financial District", "Madhapur",
                               "Kokapet", "Nanakramguda"] else 0,
            "PROPERTY_TYPE": query.get("property_type", "Residential Apartment"),
            "LOCALITY":      query.get("locality", "Kondapur"),
            "FURNISH_LABEL": query.get("furnish", "Semi-Furnished"),
            "AGE_LABEL":     query.get("age", "New"),
            "FACING_LABEL":  query.get("facing", "East"),
            "AMENITY_STR":   query.get("amenities", "Lift Security Park Gymnasium"),
        }

        num_cols = ["BEDROOM_NUM", "AREA_SQFT", "PRICE_LAKHS", "PPS",
                    "AMENITY_COUNT", "IS_PREMIUM"]
        cat_cols = ["PROPERTY_TYPE", "LOCALITY",
                    "FURNISH_LABEL", "AGE_LABEL", "FACING_LABEL"]

        num_vec = self.scaler.transform(pd.DataFrame([[row[c] for c in num_cols]], columns=num_cols))
        cat_vec = self.ohe.transform(pd.DataFrame([[row[c] for c in cat_cols]], columns=cat_cols))
        am_vec  = self.tfidf.transform([row["AMENITY_STR"]])

        q_mat = hstack([csr_matrix(num_vec) * 1.4,
                        cat_vec * 1.8,
                        am_vec * 0.8]).tocsr()

        sims = cosine_similarity(q_mat, self.matrix).ravel()

        # Soft filter: within ±40% budget
        budget = query.get("budget_lakhs")
        if budget:
            mask = (self.df["PRICE_LAKHS"] >= budget * 0.6) & \
                   (self.df["PRICE_LAKHS"] <= budget * 1.6)
            sims = np.where(mask, sims, sims * 0.5)

        top = sims.argsort()[::-1][:k]
        out = self.df.iloc[top].copy()
        out["SIMILARITY"] = sims[top]
        return out


if __name__ == "__main__":
    rec = PropertyRecommender()
    demo = rec.recommend_by_query({
        "locality": "Kondapur", "bhk": 3, "budget_lakhs": 120,
        "area_sqft": 1500, "property_type": "Residential Apartment",
    })
    print(demo[["LOCALITY", "BEDROOM_NUM", "AREA_SQFT",
                "PRICE_LAKHS", "SIMILARITY"]])
