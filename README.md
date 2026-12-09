# The Dawn Chorus of Aotearoa

**#30DayMapChallenge 2026, Day 11: Senses: Sound**

A poster and an animation of New Zealand bird sound recordings from GBIF, showing where, when and at what pitch Aotearoa sings. First light takes about 49 minutes to cross the main islands (East Cape to Fiordland), and the animation follows that sunrise front west as the recordings "wake up".

Layout and method inspired by Fernando Dorantes Nieto's Mexico version of Day 11 (@FerDoranNie). All code here is original Python, rebuilt for New Zealand.

## Outputs

| File | What it is |
| :--- | :--- |
| `outputs/nz_dawn_chorus_poster.png` | Poster, 300 dpi |
| `outputs/nz_dawn_wave.mp4` | Sunrise wave animation |
| `outputs/nz_dawn_wave.gif` | Same animation as a GIF |

## Run it

```bash
pip install -r requirements.txt
python scripts/01_download_gbif.py
python scripts/02_process.py
python scripts/03_poster.py
python scripts/04_animation.py
```

## Method

- **Data:** GBIF occurrence search, `country=NZ`, `taxonKey=212` (Aves), `mediaType=Sound`, with coordinates.
- **Hexagons:** approximate 28 km hexes coloured by mean dominant frequency.
- **Sunrise front:** 4 minutes per degree of longitude, from East Cape (178.55°E) to Fiordland (166.40°E).
- **Frequencies:** family-level approximate dominant frequencies (reference values, not measured).

## Read this before you publish

1. The frequencies are assumptions, not measurements.
2. Recording effort is not bird abundance.
3. Clock times are as recorded locally.

Made for exploring how Aotearoa sounds.
