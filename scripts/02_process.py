#!/usr/bin/env python3
"""02_process.py — clean, parse times, attach frequency traits and habitat."""
import os
import pandas as pd
import numpy as np

BASE = os.path.dirname(os.path.dirname(__file__))
RAW = os.path.join(BASE, "data", "raw", "nz_bird_sounds_raw.csv")
OUT = os.path.join(BASE, "data", "processed")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(RAW)
df = df.dropna(subset=["latitude", "longitude", "species"])
df = df[df["coordinateUncertaintyInMeters"].fillna(0) <= 10000]
df = df[(df["longitude"].between(166, 179)) & (df["latitude"].between(-47.5, -34))]

df["eventDate"] = pd.to_datetime(df["eventDate"], errors="coerce")
df["hour"] = df["eventDate"].dt.hour
df["minute"] = df["eventDate"].dt.minute
df.loc[df["hour"].eq(0) & df["minute"].eq(0), "hour"] = np.nan

FAMILY_KHZ = {
    "Meliphagidae": 3.2, "Acanthizidae": 5.0, "Rhipiduridae": 5.2,
    "Strigidae": 1.0, "Nestoridae": 1.8, "Apterygidae": 1.6,
    "Zosteropidae": 4.8, "Turdidae": 2.8, "Petroicidae": 4.0,
    "Fringillidae": 4.0,
}
df["freq_khz"] = df["family"].map(FAMILY_KHZ).fillna(3.5)
df["freq_band"] = pd.cut(df["freq_khz"], bins=[0, 2.6, 4.3, 10],
                         labels=["Low (<2.6 kHz)", "Mid (2.6–4.3 kHz)", "High (>4.3 kHz)"])

def region(lat):
    if lat > -38.5:
        return "Northern North Island"
    elif lat > -43:
        return "Northern South Island"
    else:
        return "Southern South Island & Stewart"
df["region"] = df["latitude"].apply(region)

df.to_csv(os.path.join(OUT, "nz_soundscape_processed.csv"), index=False)
print(f"Processed {len(df)} records")
