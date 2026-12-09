#!/usr/bin/env python3
"""
Quick interactive Folium map of NZ bird sound recordings.
"""
import os
import pandas as pd
import folium
from folium.plugins import MarkerCluster

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "data")
OUT_DIR = os.path.join(BASE, "outputs")
CSV = os.path.join(DATA_DIR, "nz_bird_sounds_sample.csv")

df = pd.read_csv(CSV)
print(f"Mapping {len(df)} points")

# Centre on NZ — using free Esri World Street Map tiles (no API key, no OSM block)
m = folium.Map(
    location=[-41.0, 174.0],
    zoom_start=5,
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
    attr='Tiles &copy; Esri &mdash; Source: Esri, DeLorme, NAVTEQ, USGS, Intermap, iPC, NRCAN, Esri Japan, METI, Esri China (Hong Kong), Esri (Thailand), TomTom, 2012'
)

# Cluster for performance
cluster = MarkerCluster(name="Recordings").add_to(m)

# Limit markers for browser performance
sample = df.sample(min(800, len(df)), random_state=1)

for _, row in sample.iterrows():
    popup = f"<b>{row['species']}</b><br>{row.get('vernacularName','')}<br>Hour: {row['hour']}<br>Island: {row['island']}"
    color = "#1f77b4" if row["island"] == "North Island" else "#2ca02c" if row["island"] == "South Island" else "#d62728"
    folium.CircleMarker(
        location=[row["latitude"], row["longitude"]],
        radius=4,
        color=color,
        fill=True,
        fillOpacity=0.7,
        popup=folium.Popup(popup, max_width=250),
    ).add_to(cluster)

folium.LayerControl().add_to(m)
out_html = os.path.join(OUT_DIR, "nz_birds_interactive_map.html")
m.save(out_html)
print(f"Saved interactive map: {out_html}")
