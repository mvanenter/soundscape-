#!/usr/bin/env python3
"""
NZ Bird Soundscape — Data Pipeline (adapted from FerDoranNie day11_data_pipeline.R)
Stages:
  1. Load GBIF sound sample (or expand later)
  2. Assign bioacoustic traits by family (frequency kHz + diel guild)
  3. Calculate solar dawn delay from eastern NZ
  4. Summarise for poster / animation
"""

import os
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "data")
os.makedirs(DATA_DIR, exist_ok=True)

CSV_IN = os.path.join(DATA_DIR, "nz_bird_sounds_sample.csv")
CSV_OUT = os.path.join(DATA_DIR, "nz_soundscape_processed.csv")

df = pd.read_csv(CSV_IN)
print(f"Loaded {len(df)} records")

def assign_traits(row):
    family = str(row.get("family", ""))
    if family in ["Strigidae", "Tytonidae"]:
        freq = 1.4
    elif family in ["Caprimulgidae"]:
        freq = 1.7
    elif family in ["Columbidae"]:
        freq = 1.5
    elif family in ["Psittacidae"]:
        freq = 2.2
    elif family in ["Acanthizidae"]:
        freq = 4.8
    elif family in ["Meliphagidae"]:
        freq = 3.6
    elif family in ["Notiomystidae"]:
        freq = 3.9
    elif family in ["Callaeidae"]:
        freq = 2.8
    elif family in ["Petroicidae"]:
        freq = 4.2
    elif family in ["Mohouidae"]:
        freq = 4.6
    elif family in ["Rhipiduridae"]:
        freq = 5.1
    elif family in ["Zosteropidae"]:
        freq = 4.4
    elif family in ["Turdidae"]:
        freq = 3.2
    elif family in ["Fringillidae"]:
        freq = 4.7
    elif family in ["Passeridae", "Sturnidae"]:
        freq = 4.0
    else:
        freq = 3.8

    if family in ["Strigidae", "Tytonidae", "Caprimulgidae"]:
        guild = "Nocturnal / Crepuscular"
    elif family in ["Psittacidae", "Meliphagidae", "Acanthizidae"]:
        guild = "Dawn chorus (early)"
    else:
        guild = "Dawn chorus & diurnal"

    if freq < 2.6:
        band = "Low (<2.6 kHz)"
    elif freq <= 4.3:
        band = "Mid (2.6–4.3 kHz)"
    else:
        band = "High (>4.3 kHz)"

    return pd.Series({"freq_khz": freq, "diel_guild": guild, "freq_band": band})

traits = df.apply(assign_traits, axis=1)
df = pd.concat([df, traits], axis=1)

def species_offset(s):
    if pd.isna(s):
        return 0.0
    return ((sum(ord(c) for c in str(s)) % 41) - 20) / 100.0

df["freq_khz"] = (df["freq_khz"] + df["species"].apply(species_offset)).clip(0.8, 7.5)

EAST_LON = 178.5
df["dawn_delay_min"] = np.maximum(0, (EAST_LON - df["longitude"]) * 4.0)

def macro_habitat(row):
    lat, lon = row["latitude"], row["longitude"]
    if lat > -38.0:
        return "Northern forest & coast"
    elif lat > -42.0 and lon > 172.5:
        return "Central forest & mountains"
    elif lat < -44.5:
        return "Southern forest & Stewart"
    else:
        return "Open / agricultural"

df["macro_habitat"] = df.apply(macro_habitat, axis=1)
df.to_csv(CSV_OUT, index=False)
print(f"Saved processed: {CSV_OUT}")
print(f"Unique species: {df['species'].nunique()}")
print(f"Mean frequency: {df['freq_khz'].mean():.2f} kHz")
print("=== Pipeline complete ===")
