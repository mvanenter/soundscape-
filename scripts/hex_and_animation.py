#!/usr/bin/env python3
"""NZ Dawn Chorus — Hex-grid summary + frequency-coloured animation"""

import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from shapely.geometry import Point
from shapely.ops import unary_union, polygonize
import imageio.v2 as imageio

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
        nz = nz[nz.geometry.area > 0.5].reset_index(drop=True)
        nz = nz.dissolve().reset_index(drop=True)
    else:
        nz = nz_lines.dissolve().convex_hull.buffer(0.05).reset_index(drop=True)
        nz = gpd.GeoDataFrame(geometry=nz, crs="EPSG:4326")
else:
    nz = gpd.read_file(os.path.join(DATA_DIR, "nz_boundary.geojson")).to_crs(epsg=4326)

FREQ_COLORS = ["#4C1D95", "#6D28D9", "#2563EB", "#06B6D4", "#10B981", "#F59E0B", "#FDE047"]
freq_cmap = LinearSegmentedColormap.from_list("freq", FREQ_COLORS)

print("Building hex grid...")
xmin, ymin, xmax, ymax = 166.0, -47.5, 179.5, -34.0
hex_size = 0.55

def make_hexes(xmin, ymin, xmax, ymax, size):
    hexes = []
    dx = size * 1.5
    dy = size * np.sqrt(3)
    y = ymin
    row = 0
    while y < ymax:
        x = xmin if row % 2 == 0 else xmin + dx/2
        while x < xmax:
            hexes.append(Point(x, y).buffer(size * 0.55, resolution=6))
            x += dx
        y += dy
        row += 1
    return gpd.GeoDataFrame(geometry=hexes, crs="EPSG:4326")

hexes = make_hexes(xmin, ymin, xmax, ymax, hex_size)
hexes = gpd.overlay(hexes, nz, how="intersection")
hexes = hexes[hexes.geometry.area > 0.01].reset_index(drop=True)
hexes["hex_id"] = hexes.index

pts = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df.longitude, df.latitude), crs="EPSG:4326")
joined = gpd.sjoin(pts, hexes[["hex_id", "geometry"]], how="left", predicate="within")

hex_stats = joined.groupby("hex_id").agg(
    n_rec=("species", "count"),
    n_sp=("species", "nunique"),
    mean_freq=("freq_khz", "mean"),
    mean_dawn=("dawn_delay_min", "mean"),
).reset_index()

hexes = hexes.merge(hex_stats, on="hex_id", how="left")
hexes.to_file(os.path.join(DATA_DIR, "nz_hex_summary.geojson"), driver="GeoJSON")
print(f"Hexes with data: {hexes['n_rec'].notna().sum()}")

fig, ax = plt.subplots(figsize=(8, 10), dpi=120, facecolor="#F7F4EB")
nz.plot(ax=ax, color="#162235", edgecolor="#24344D", linewidth=0.5)
hexes_valid = hexes.dropna(subset=["mean_freq"])
if len(hexes_valid) > 0:
    hexes_valid.plot(ax=ax, column="mean_freq", cmap=freq_cmap, vmin=2.0, vmax=5.0,
                     edgecolor="#0F172A", linewidth=0.3, alpha=0.85, legend=True,
                     legend_kwds={"label": "Mean frequency (kHz)", "shrink": 0.6})
ax.set_xlim(166, 179.5)
ax.set_ylim(-47.5, -34)
ax.set_aspect("equal")
ax.set_title("Aotearoa Bioacoustic Hex Grid\nMean dominant frequency per cell", fontsize=13, fontweight="bold", color="#0F172A")
ax.set_facecolor("#DCE6F2")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "nz_hex_frequency_map.png"), bbox_inches="tight", facecolor=fig.get_facecolor(), dpi=130)
plt.close()

print("Rendering frequency-coloured animation...")
frames = []
n_frames = 40
lons = np.linspace(179.0, 166.5, n_frames)

for i, front in enumerate(lons):
    fig, ax = plt.subplots(figsize=(10, 8.5), dpi=100, facecolor="#162235")
    nz.plot(ax=ax, color="#24344D", edgecolor="#162235", linewidth=0.5)
    ax.axvspan(166.0, front, color="#090E1A", alpha=0.5, zorder=2)
    ax.axvspan(max(166, front-1.0), min(179.5, front+1.0), color="#F59E0B", alpha=0.15, zorder=3)
    awake = df[df["longitude"] >= front]
    if len(awake):
        ax.scatter(awake["longitude"], awake["latitude"],
                   c=awake["freq_khz"], cmap=freq_cmap, vmin=1.5, vmax=5.5,
                   s=8, alpha=0.8, linewidths=0, zorder=5)
    ax.axvline(front, color="#F59E0B", linewidth=2.0, alpha=0.9, zorder=6)
    ax.set_xlim(166.0, 179.5)
    ax.set_ylim(-47.5, -34.0)
    ax.set_aspect("equal")
    ax.set_facecolor("#DCE6F2")
    ax.set_title(f"Aotearoa Dawn Chorus Wave  ·  Front {front:.1f}°E\nPoints coloured by frequency (kHz)",
                 color="white", fontsize=12, fontweight="bold", pad=8)
    ax.tick_params(colors="white", labelsize=7)
    ax.text(0.02, 0.03, f"Awake: {len(awake)} / {len(df)} recordings",
            transform=ax.transAxes, fontsize=9, color="#0F172A", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#FBF9F3", edgecolor="#94A3B8", alpha=0.95))
    import io
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=fig.get_facecolor(), bbox_inches="tight")
    buf.seek(0)
    frames.append(imageio.imread(buf))
    plt.close()

imageio.mimsave(os.path.join(OUT_DIR, "nz_dawn_wave_frequency.mp4"), frames, fps=8, quality=8)
print("Done.")
