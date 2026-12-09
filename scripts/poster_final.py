#!/usr/bin/env python3
"""NZ Dawn Chorus — Editorial poster using processed bioacoustic traits"""

import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.colors import LinearSegmentedColormap
from shapely.ops import unary_union, polygonize

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE, "data")
OUT_DIR = os.path.join(BASE, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_csv(os.path.join(DATA_DIR, "nz_soundscape_processed.csv"))

# Prefer LINZ Topo 1:50k coastline if present, else fall back to GeoJSON
linz_gpkg = os.path.join(DATA_DIR, "lds-nz-coastlines-topo-150k-GPKG", "nz-coastlines-topo-150k.gpkg")
if os.path.exists(linz_gpkg):
    nz_lines = gpd.read_file(linz_gpkg).to_crs(epsg=4326)
    lines = unary_union(nz_lines.geometry)
    polygons = list(polygonize(lines))
    if polygons:
        nz = gpd.GeoDataFrame(geometry=polygons, crs="EPSG:4326")
        # Keep all reasonably sized landmasses (North + South + Stewart)
        nz = nz[nz.geometry.area > 0.05].reset_index(drop=True)
        nz = nz.dissolve().reset_index(drop=True)
    else:
        nz = gpd.read_file(os.path.join(DATA_DIR, "nz_boundary.geojson")).to_crs(epsg=4326)
else:
    nz = gpd.read_file(os.path.join(DATA_DIR, "nz_boundary.geojson")).to_crs(epsg=4326)

CREAM = "#F7F4EB"
OCEAN = "#DCE6F2"
PANEL = "#FBF9F3"
INK = "#0F172A"
SLATE = "#334155"
NAVY_D = "#162235"
FREQ_COLORS = ["#4C1D95", "#6D28D9", "#2563EB", "#06B6D4", "#10B981", "#F59E0B", "#FDE047"]
freq_cmap = LinearSegmentedColormap.from_list("freq", FREQ_COLORS)

fig = plt.figure(figsize=(20, 13), dpi=140, facecolor=CREAM)
gs = GridSpec(2, 2, figure=fig, height_ratios=[1.2, 1], width_ratios=[1.45, 1],
              hspace=0.30, wspace=0.18, left=0.05, right=0.97, top=0.90, bottom=0.05)

fig.suptitle("THE DAWN CHORUS OF AOTEAROA\nAcoustic Geography of New Zealand Bird Sound Recordings",
             fontsize=17, fontweight="bold", color=INK, y=0.965)
fig.text(0.5, 0.932, "GBIF sound occurrences · Family-level frequency traits · Solar dawn delay · Adapted from #30DayMapChallenge 2026 Day 11",
         ha="center", fontsize=9, color=SLATE, style="italic")

axA = fig.add_subplot(gs[0, 0])
nz.plot(ax=axA, color=NAVY_D, edgecolor="#24344D", linewidth=0.6)
sc = axA.scatter(df["longitude"], df["latitude"], c=df["freq_khz"],
                 cmap=freq_cmap, vmin=1.5, vmax=5.5, s=11, alpha=0.75, linewidths=0, zorder=5)
for lon in np.linspace(178.2, 167.2, 6):
    axA.axvline(lon, color=INK, alpha=0.22, linestyle="--", linewidth=0.5)
axA.set_xlim(166.1, 179.3)
axA.set_ylim(-47.3, -34.3)
axA.set_aspect("equal")
axA.set_title("A. Bioacoustic Geography & Frequency\n(coloured by dominant frequency kHz)",
              fontsize=11.5, fontweight="bold", color=INK, loc="left")
axA.set_facecolor(OCEAN)
cbar = plt.colorbar(sc, ax=axA, shrink=0.52, pad=0.012)
cbar.set_label("Dominant frequency (kHz)", fontsize=8, color=INK)
axA.tick_params(labelsize=6.5, colors=SLATE)

axB = fig.add_subplot(gs[0, 1], projection="polar")
hc = df["hour"].dropna().astype(int).value_counts().reindex(range(24), fill_value=0)
theta = np.linspace(0, 2*np.pi, 24, endpoint=False)
cols = ["#D97706" if 5 <= h <= 9 else "#4F46E5" for h in range(24)]
axB.bar(theta, hc.values, width=0.22, color=cols, alpha=0.85, edgecolor="white", linewidth=0.3)
axB.set_theta_zero_location("N")
axB.set_theta_direction(-1)
axB.set_xticks(theta)
axB.set_xticklabels([f"{h:02d}" for h in range(24)], fontsize=6.5)
axB.set_yticklabels([])
axB.set_title("B. Circadian Clock\n(orange = dawn 05:00–09:00)",
              fontsize=11.5, fontweight="bold", color=INK, pad=14, loc="left")

axC = fig.add_subplot(gs[1, 0])
top = df["species"].value_counts().head(10)
axC.barh(range(len(top)), top.values, color="#10B981", alpha=0.85)
axC.set_yticks(range(len(top)))
axC.set_yticklabels(top.index, fontsize=7.5)
axC.invert_yaxis()
axC.set_xlabel("Number of sound recordings", fontsize=9, color=INK)
axC.set_title("C. Most Frequently Recorded Species", fontsize=11.5, fontweight="bold", color=INK, loc="left")
axC.set_facecolor(PANEL)
for i, v in enumerate(top.values):
    axC.text(v + 1, i, str(v), va="center", fontsize=6.5, color=INK)
axC.spines["top"].set_visible(False)
axC.spines["right"].set_visible(False)

axD = fig.add_subplot(gs[1, 1])
habitats = df["macro_habitat"].unique()
bands = ["Low (<2.6 kHz)", "Mid (2.6–4.3 kHz)", "High (>4.3 kHz)"]
band_colors = ["#4C1D95", "#06B6D4", "#F59E0B"]
bottom = np.zeros(len(habitats))
for band, col in zip(bands, band_colors):
    vals = []
    for h in habitats:
        sub = df[df["macro_habitat"] == h]
        vals.append(100 * (sub["freq_band"] == band).mean() if len(sub) else 0)
    axD.barh(range(len(habitats)), vals, left=bottom, color=col, label=band, alpha=0.85)
    bottom += vals
axD.set_yticks(range(len(habitats)))
axD.set_yticklabels(habitats, fontsize=7.5)
axD.set_xlabel("% of recordings", fontsize=9)
axD.set_title("D. Frequency Band by Habitat\n(Acoustic Adaptation proxy)", fontsize=11.5, fontweight="bold", color=INK, loc="left")
axD.legend(fontsize=6.5, loc="lower right")
axD.set_facecolor(PANEL)
axD.spines["top"].set_visible(False)
axD.spines["right"].set_visible(False)

fig.text(0.5, 0.012,
         "Data: GBIF sample. Frequencies assigned by family (Morton 1975 style). Dawn delay = 4 min per degree west of ~178.5°E. Coastline: LINZ Topo 1:50k when available.",
         ha="center", fontsize=7, color=SLATE, style="italic")

out = os.path.join(OUT_DIR, "nz_dawn_chorus_poster_final.png")
plt.savefig(out, bbox_inches="tight", facecolor=fig.get_facecolor(), dpi=140)
print("Saved:", out)
plt.close()
