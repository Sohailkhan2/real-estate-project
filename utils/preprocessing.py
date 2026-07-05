"""
Data preprocessing & feature engineering for Hyderabad real-estate dataset.

Run:  python utils/preprocessing.py
Output: data/hyderabad_clean.csv
"""

import ast
import re
import os
import numpy as np
import pandas as pd

RAW_PATH   = os.path.join("data", "hyderabad.csv")
CLEAN_PATH = os.path.join("data", "hyderabad_clean.csv")

# ---- Mapping tables (Magicbricks internal codes -> human readable) ----
FURNISH_MAP = {0: "Unfurnished", 1: "Semi-Furnished", 2: "Furnished", 4: "Unfurnished"}
FACING_MAP  = {0: "Not-Specified", 1: "East", 2: "West", 3: "North", 4: "South",
               5: "North-East", 6: "North-West", 7: "South-East", 8: "South-West"}
AGE_MAP     = {0: "New", 1: "0-1 Yr", 2: "1-5 Yr", 3: "5-10 Yr", 5: "New",
               6: "Under Construction"}
TRANSACT_MAP = {1.0: "Resale", 2.0: "New"}

AMENITY_LOOKUP = {
    "5": "Lift", "6": "Power-Backup", "8": "Security", "9": "Park",
    "17": "Reserved-Parking", "19": "Club-House", "20": "Swimming-Pool",
    "21": "Gymnasium", "23": "Water-Storage", "24": "Rain-Water-Harvesting",
    "29": "Vaastu-Compliant", "30": "Maintenance-Staff", "32": "Waste-Disposal",
    "40": "Feng-Shui", "41": "Intercom", "44": "Piped-Gas",
    "47": "Fire-Alarm", "103": "Wifi", "104": "Servant-Room",
    "105": "Visitor-Parking", "106": "ATM",
}


# ------------------------------------------------------------------ #
def _parse_location(cell):
    """Extract LOCALITY_NAME, BUILDING_NAME, SOCIETY_NAME from JSON-ish string."""
    try:
        d = ast.literal_eval(cell) if isinstance(cell, str) else {}
        return pd.Series({
            "LOCALITY":  d.get("LOCALITY_NAME"),
            "SOCIETY":   d.get("SOCIETY_NAME"),
            "BUILDING":  d.get("BUILDING_NAME"),
        })
    except Exception:
        return pd.Series({"LOCALITY": None, "SOCIETY": None, "BUILDING": None})


def _parse_area_sqft(txt):
    """'1350 sq.ft.' / '1503 sq.m.' -> float sqft."""
    if not isinstance(txt, str):
        return np.nan
    m = re.search(r"([\d,\.]+)\s*(sq\.?\s*ft|sq\.?\s*m|sqft|sqm)", txt.lower())
    if not m:
        m = re.search(r"([\d,\.]+)", txt)
        return float(m.group(1).replace(",", "")) if m else np.nan
    val = float(m.group(1).replace(",", ""))
    if "m" in m.group(2):
        val *= 10.7639
    return val


def _amenities_to_list(cell):
    if not isinstance(cell, str) or not cell.strip():
        return []
    return [AMENITY_LOOKUP.get(t.strip(), f"Amenity-{t.strip()}")
            for t in cell.split(",") if t.strip()]


def _canonical_locality(name):
    """Normalise KPHB, Hi-Tech City, Tolichowki spelling variants."""
    if not isinstance(name, str):
        return "Unknown"
    n = name.strip().title()
    aliases = {
        "Kphb": "KPHB Colony", "Kukatpally": "KPHB Colony",
        "Hi Tech City": "Hitech City", "Hitec City": "Hitech City",
        "Hi-Tech City": "Hitech City",
        "Toli Chowki": "Tolichowki", "Tolichoki": "Tolichowki",
        "Banjara Hills": "Banjara Hills",
        "Jubilee Hills": "Jubilee Hills",
    }
    return aliases.get(n, n)


# ------------------------------------------------------------------ #
def build_clean_dataset(raw_path=RAW_PATH, out_path=CLEAN_PATH, save=True):
    df = pd.read_csv(raw_path, low_memory=False)

    # 1. Extract locality / society / building
    loc_df = df["location"].apply(_parse_location)
    df = pd.concat([df, loc_df], axis=1)
    df["LOCALITY"] = df["LOCALITY"].apply(_canonical_locality)

    # 2. Property price ➜ single value (mean of min/max in Lakhs)
    df["PRICE_LAKHS"] = (df["MIN_PRICE"] + df["MAX_PRICE"]) / 2 / 1e5
    df.loc[df["PRICE_LAKHS"] <= 0, "PRICE_LAKHS"] = np.nan

    # 3. Area (sqft)
    df["AREA_SQFT"] = df["AREA"].apply(_parse_area_sqft)
    # Fallback to MIN_AREA_SQFT/MAX_AREA_SQFT (these are actually in sq-m in raw)
    fallback = ((df["MIN_AREA_SQFT"] + df["MAX_AREA_SQFT"]) / 2) * 10.7639
    df["AREA_SQFT"] = df["AREA_SQFT"].fillna(fallback)

    # 4. Price per sqft
    df["PPS"] = df["PRICE_PER_UNIT_AREA"]
    df.loc[df["PPS"] <= 0, "PPS"] = np.nan
    # If PPS missing but we have price + area, compute it
    mask = df["PPS"].isna() & df["PRICE_LAKHS"].notna() & df["AREA_SQFT"].gt(0)
    df.loc[mask, "PPS"] = (df.loc[mask, "PRICE_LAKHS"] * 1e5) / df.loc[mask, "AREA_SQFT"]

    # 5. Categorical mappings
    df["FURNISH_LABEL"]  = df["FURNISH"].map(FURNISH_MAP).fillna("Unfurnished")
    df["FACING_LABEL"]   = df["FACING"].map(FACING_MAP).fillna("Not-Specified")
    df["AGE_LABEL"]      = df["AGE"].map(AGE_MAP).fillna("New")
    df["TRANSACT_LABEL"] = df["TRANSACT_TYPE"].map(TRANSACT_MAP).fillna("Resale")

    # 6. Bedrooms, balconies, floors
    df["BEDROOM_NUM"] = pd.to_numeric(df["BEDROOM_NUM"], errors="coerce").fillna(0).astype(int)
    df["BALCONY_NUM"] = pd.to_numeric(df["BALCONY_NUM"], errors="coerce").fillna(0).astype(int)
    df["TOTAL_FLOOR"] = pd.to_numeric(df["TOTAL_FLOOR"], errors="coerce").fillna(0).astype(int)
    df["FLOOR_NUM_CLEAN"] = pd.to_numeric(df["FLOOR_NUM"], errors="coerce").fillna(0).astype(int)

    # 7. Amenities
    df["AMENITY_LIST"]  = df["AMENITIES"].apply(_amenities_to_list)
    df["AMENITY_COUNT"] = df["AMENITY_LIST"].apply(len)
    df["AMENITY_STR"]   = df["AMENITY_LIST"].apply(lambda l: ", ".join(l))

    # 8. Feature engineering
    df["IS_PREMIUM"] = df["LOCALITY"].isin(
        ["Jubilee Hills", "Banjara Hills", "Hitech City", "Gachibowli",
         "Financial District", "Madhapur", "Kokapet", "Nanakramguda"]
    ).astype(int)

    df["AREA_PER_BHK"] = np.where(
        df["BEDROOM_NUM"] > 0,
        df["AREA_SQFT"] / df["BEDROOM_NUM"],
        df["AREA_SQFT"],
    )
    df["FLOOR_RATIO"] = np.where(
        df["TOTAL_FLOOR"] > 0,
        df["FLOOR_NUM_CLEAN"] / df["TOTAL_FLOOR"],
        0,
    )

    # 9. Verified flag
    df["VERIFIED_FLAG"] = df["VERIFIED"].fillna("N").astype(str).str.upper().eq("Y").astype(int)

    # 10. Drop garbage / outliers
    df = df[df["PROPERTY_TYPE"] != "Other"]
    df = df[df["AREA_SQFT"].between(100, 20000)]
    df = df[df["PRICE_LAKHS"].between(5, 5000)]      # ₹5L – ₹50Cr
    df = df[df["PPS"].between(500, 60000)]

    keep_cols = [
        "PROP_ID", "PROPERTY_TYPE", "CITY", "LOCALITY", "SOCIETY", "BUILDING",
        "BEDROOM_NUM", "BALCONY_NUM", "AREA_SQFT", "AREA_PER_BHK",
        "FLOOR_NUM_CLEAN", "TOTAL_FLOOR", "FLOOR_RATIO",
        "FURNISH_LABEL", "FACING_LABEL", "AGE_LABEL", "TRANSACT_LABEL",
        "AMENITY_COUNT", "AMENITY_STR",
        "VERIFIED_FLAG", "IS_PREMIUM",
        "PPS", "PRICE_LAKHS", "DESCRIPTION",
    ]
    df = df[keep_cols].reset_index(drop=True)

    if save:
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        df.to_csv(out_path, index=False)
        print(f"✔ Clean dataset saved: {out_path}  |  rows={len(df)}")
    return df


if __name__ == "__main__":
    build_clean_dataset()
