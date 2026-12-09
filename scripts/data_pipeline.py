#!/usr/bin/env python3
"""
NZ Birds Soundscape — Data Pipeline (direct API)
Fetches GBIF sound occurrences for birds in New Zealand.
"""

import os
import time
import requests
import pandas as pd
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "data")
os.makedirs(DATA_DIR, exist_ok=True)
OUT_CSV = os.path.join(DATA_DIR, "nz_bird_sounds.csv")

API = "https://api.gbif.org/v1/occurrence/search"
PARAMS_BASE = {
    "country": "NZ",
    "taxonKey": "212",
    "mediaType": "Sound",
    "hasCoordinate": "true",
    "limit": 300,
}

print("=== NZ Birds Soundscape Data Pipeline ===")

all_records = []
offset = 0
total = None

while True:
    params = {**PARAMS_BASE, "offset": offset}
    print(f"Fetching offset {offset}...", flush=True)
    try:
        r = requests.get(API, params=params, timeout=60)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(2)
        continue
    
    if total is None:
        total = data.get("count", 0)
        print(f"Total records: {total}", flush=True)
    
    results = data.get("results", [])
    if not results:
        break
    
    all_records.extend(results)
    print(f"  Got {len(results)} (total fetched: {len(all_records)})", flush=True)
    
    offset += 300
    if offset >= total or data.get("endOfRecords", False):
        break
    time.sleep(0.5)

print(f"Fetched {len(all_records)} records.")

rows = []
for r in all_records:
    lat = r.get("decimalLatitude")
    lon = r.get("decimalLongitude")
    if lat is None or lon is None:
        continue
    
    species = r.get("species") or r.get("scientificName") or "Unknown"
    vernacular = r.get("vernacularName") or ""
    family = r.get("family") or ""
    
    event_date = r.get("eventDate")
    hour = month = year = None
    if event_date:
        try:
            dt_str = event_date.replace("Z", "+00:00")
            if "T" in dt_str:
                dt = datetime.fromisoformat(dt_str.split("+")[0].split(".")[0])
            else:
                dt = datetime.fromisoformat(dt_str[:10])
            hour = dt.hour
            month = dt.month
            year = dt.year
        except Exception:
            pass
    
    media_url = None
    media = r.get("media") or []
    if media and isinstance(media, list) and len(media) > 0:
        media_url = media[0].get("identifier")
    
    rows.append({
        "gbif_key": r.get("key"),
        "species": species,
        "vernacularName": vernacular,
        "family": family,
        "latitude": lat,
        "longitude": lon,
        "eventDate": event_date,
        "hour": hour,
        "month": month,
        "year": year,
        "dataset": r.get("datasetName") or "",
        "media_url": media_url,
    })

df = pd.DataFrame(rows)
print(f"Processed {len(df)} valid records.")

def classify_island(lat, lon):
    if lat is None or lon is None:
        return "Unknown"
    if lat > -41.3:
        return "North Island"
    elif lat < -45.5:
        return "Stewart Island / South"
    else:
        return "South Island"

df["island"] = df.apply(lambda x: classify_island(x["latitude"], x["longitude"]), axis=1)
df["is_dawn_window"] = df["hour"].apply(lambda h: pd.notna(h) and 5 <= h <= 9)

df.to_csv(OUT_CSV, index=False)
print(f"Saved {len(df)} rows to {OUT_CSV}")
print(f"Unique species: {df['species'].nunique()}")
print(f"With hour: {df['hour'].notna().sum()}")
print(df["island"].value_counts().to_string())
print("=== Done ===")
