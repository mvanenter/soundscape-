#!/usr/bin/env python3
"""03_poster.py — editorial poster matching the preview layout."""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.colors import LinearSegmentedColormap
from shapely.geometry import Point

BASE = os.path.dirname(os.path.dirname(__file__))
DATA = os.path.join(BASE, "data", "processed", "nz_soundscape_processed.csv")
OUT = os.path.join(BASE, "outputs")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(DATA)
nz = gpd.read_file(os.path.join(BASE, "data", "nz_boundary.geojson")).to_crs(epsg=4326)

FREQ_COLORS = ["#4C1D95", "#6D28D9", "#2563EB", "#06B6D4", "#10B981", "#F59E0B", "#FDE047"]
freq_cmap = LinearSegmentedColormap.from_list("freq", FREQ_COLORS)

fig = plt.figure(figsize=(18, 12), dpi=150, facecolor="#F7F4EB")
gs = GridSpec(2, 2, figure=fig, height_ratios=[1.3, 1], width_ratios=[1.4, 1],
              hspace=0.28, wspace=0.15, left=0.05, right=0.97, top=0.92, bottom=0.06)

fig.suptitle("THE DAWN CHORUS OF AOTEAROA: A WAVE OF BIRDSONG FROM EAST CAPE TO FIORDLAND",
             fontsize=16, fontweight="bold", color="#0F172A")
fig.text(0.5, 0.945, "First light takes about 49 minutes to cross the main islands. Mapped here: bird sound recordings from GBIF.",
         ha="center", fontsize=9, color="#334155", style="italic")

axA = fig.add_subplot(gs[0, 0])
nz.plot(ax=axA, color="#162235", edgecolor="#24344D", linewidth=0.5)
hex_size = 0.4
xmin, ymin, xmax, ymax = 166, -47.5, 179.5, -34
hexes = []
dx, dy = hex_size * 1.5, hex_size * np.sqrt(3)
y, row = ymin, 0
while y < ymax:
    x = xmin if row % 2 == 0 else xmin + dx/2
    while x < xmax:
        hexes.append(Point(x, y).buffer(hex_size * 0.5, resolution=6))
        x += dx
    y += dy
    row += 1
hex_gdf = gpd.GeoDataFrame(geometry=hexes, crs="EPSG:4326")
hex_gdf = gpd.overlay(hex_gdf, nz, how="intersection")
pts = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df.longitude, df.latitude), crs="EPSG:4326")
joined = gpd.sjoin(pts, hex_gdf, how="left", predicate="within")
stats = joined.groupby("index_right").agg(mean_freq=("freq_khz", "mean"), n=("species", "count")).reset_index()
hex_gdf = hex_gdf.reset_index().merge(stats, left_on="index", right_on="index_right", how="left")
valid = hex_gdf.dropna(subset=["mean_freq"])
if len(valid):
    valid.plot(ax=axA, column="mean_freq", cmap=freq_cmap, vmin=1.5, vmax=5.5,
               edgecolor="#0F172A", linewidth=0.2, alpha=0.8)
axA.set_xlim(166, 179.5)
axA.set_ylim(-47.5, -34)
axA.set_aspect("equal")
axA.set_title("A. Acoustic geography and sunrise isochrones", fontsize=11, fontweight="bold", loc="left")
axA.set_facecolor("#DCE6F2")

axB = fig.add_subplot(gs[0, 1])
hours = df["hour"].dropna()
if len(hours):
    axB.hist(hours, bins=24, density=True, color="#F59E0B", alpha=0.7)
axB.set_xlim(0, 24)
axB.set_title("B. The bioacoustic clock", fontsize=11, fontweight="bold", loc="left")
axB.set_xlabel("Local clock time")
axB.set_facecolor("#FBF9F3")

axC = fig.add_subplot(gs[1, 1])
regions = df["region"].unique()
bands = ["Low (<2.6 kHz)", "Mid (2.6–4.3 kHz)", "High (>4.3 kHz)"]
colors = ["#4C1D95", "#06B6D4", "#F59E0B"]
bottom = np.zeros(len(regions))
for band, col in zip(bands, colors):
    vals = [100 * (df[df.region == r]["freq_band"] == band).mean() for r in regions]
    axC.barh(range(len(regions)), vals, left=bottom, color=col, label=band)
    bottom += vals
axC.set_yticks(range(len(regions)))
axC.set_yticklabels(regions, fontsize=8)
axC.set_title("C. Frequency bands by habitat", fontsize=11, fontweight="bold", loc="left")
axC.legend(fontsize=7, loc="lower right")
axC.set_facecolor("#FBF9F3")

axD = fig.add_subplot(gs[1, 0])
top = df["species"].value_counts().head(12)
axD.barh(range(len(top)), top.values, color="#10B981")
axD.set_yticks(range(len(top)))
axD.set_yticklabels(top.index, fontsize=7)
axD.invert_yaxis()
axD.set_title("D. The most recorded soloists", fontsize=11, fontweight="bold", loc="left")
axD.set_facecolor("#FBF9F3")

plt.savefig(os.path.join(OUT, "nz_dawn_chorus_poster.png"), bbox_inches="tight", dpi=150, facecolor=fig.get_facecolor())
print("Poster saved")
plt.close()
