#!/usr/bin/env python3
"""01_download_gbif.py — download all NZ bird sound occurrences from GBIF."""
import os
import requests
import pandas as pd

OUT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "raw")
os.makedirs(OUT, exist_ok=True)

params = {
    "country": "NZ",
    "taxonKey": 212,
    "mediaType": "Sound",
    "hasCoordinate": "true",
    "limit": 300,
}
offset = 0
rows = []
print("Downloading GBIF sound records for New Zealand…")
while True:
    params["offset"] = offset
    r = requests.get("https://api.gbif.org/v1/occurrence/search", params=params, timeout=60)
    r.raise_for_status()
    data = r.json()
    results = data.get("results", [])
    if not results:
        break
    for rec in results:
        rows.append({
            "species": rec.get("species"),
            "family": rec.get("family"),
            "latitude": rec.get("decimalLatitude"),
            "longitude": rec.get("decimalLongitude"),
            "eventDate": rec.get("eventDate"),
            "coordinateUncertaintyInMeters": rec.get("coordinateUncertaintyInMeters"),
        })
    offset += len(results)
    if offset >= data.get("count", 0):
        break
    print(f"  {offset} records…")

df = pd.DataFrame(rows)
df.to_csv(os.path.join(OUT, "nz_bird_sounds_raw.csv"), index=False)
print(f"Saved {len(df)} records")
