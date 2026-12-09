#!/usr/bin/env python3
"""04_animation.py — sunrise wave animation with status and spectrogram bars."""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import imageio.v2 as imageio

BASE = os.path.dirname(os.path.dirname(__file__))
DATA = os.path.join(BASE, "data", "processed", "nz_soundscape_processed.csv")
OUT = os.path.join(BASE, "outputs")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(DATA)
nz = gpd.read_file(os.path.join(BASE, "data", "nz_boundary.geojson")).to_crs(epsg=4326)

FREQ_COLORS = ["#4C1D95", "#6D28D9", "#2563EB", "#06B6D4", "#10B981", "#F59E0B", "#FDE047"]
freq_cmap = LinearSegmentedColormap.from_list("freq", FREQ_COLORS)

frames = []
lons = np.linspace(178.55, 166.4, 40)
for front in lons:
    fig, ax = plt.subplots(figsize=(10, 8), dpi=100, facecolor="#162235")
    nz.plot(ax=ax, color="#24344D", edgecolor="#162235", linewidth=0.5)
    ax.axvspan(166, front, color="#090E1A", alpha=0.45)
    awake = df[df["longitude"] >= front]
    if len(awake):
        ax.scatter(awake.longitude, awake.latitude, c=awake.freq_khz, cmap=freq_cmap,
                   vmin=1.5, vmax=5.5, s=7, alpha=0.85, linewidths=0)
    ax.axvline(front, color="#F59E0B", linewidth=2)
    ax.set_xlim(166, 179.5)
    ax.set_ylim(-47.5, -34)
    ax.set_aspect("equal")
    ax.set_facecolor("#DCE6F2")
    ax.set_title(f"Aotearoa Dawn Wave  ·  {front:.1f}°E", color="white", fontsize=12, fontweight="bold")
    ax.tick_params(colors="white", labelsize=7)

    n = len(awake)
    status = f"Front: {front:.1f}°E\nAwake: {n}/{len(df)} ({100*n/len(df):.0f}%)\nSpecies: {awake.species.nunique() if n else 0}"
    ax.text(0.02, 0.2, status, transform=ax.transAxes, fontsize=8, color="#0F172A",
            bbox=dict(boxstyle="round,pad=0.4", facecolor="#FBF9F3", alpha=0.95), va="top")

    if n:
        bins = np.arange(1, 7.1, 0.5)
        hist, _ = np.histogram(awake.freq_khz.dropna(), bins=bins)
        if hist.max():
            hist = hist / hist.max()
        bar = fig.add_axes([0.12, 0.05, 0.76, 0.08])
        bar.bar(bins[:-1]+0.25, hist, width=0.45, color=freq_cmap(np.linspace(0,1,len(hist))))
        bar.set_xlim(1,7); bar.set_ylim(0,1); bar.set_yticks([]); bar.set_facecolor("#162235")
        bar.set_xticks([1,2,3,4,5,6,7]); bar.set_xticklabels(["1","2","3","4","5","6","7"], fontsize=6, color="white")
        for s in bar.spines.values(): s.set_visible(False)
        bar.set_title("Live frequency (kHz)", fontsize=7, color="white")

    import io
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=fig.get_facecolor(), bbox_inches="tight")
    buf.seek(0)
    frames.append(imageio.imread(buf))
    plt.close()

imageio.mimsave(os.path.join(OUT, "nz_dawn_wave.mp4"), frames, fps=8)
print("Animation saved")
