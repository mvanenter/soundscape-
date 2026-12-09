# Aotearoa / New Zealand Bird Soundscape
**#30DayMapChallenge style — Day 11: Senses: Sound**

A reproducible Python project that maps the acoustic geography of New Zealand birds using GBIF sound recordings.

## Concept
How do we hear New Zealand?  
This project visualises the spatial and temporal patterns of bird sound recordings across Aotearoa.

- Where people (and citizen scientists) are recording birds
- The strong dawn-chorus peak in recording activity
- Differences between North Island, South Island and Stewart Island
- The most frequently recorded species (tūī, korimako/bellbird, ruru/morepork, etc.)

## Poster

![NZ Dawn Chorus Poster](outputs/nz_dawn_chorus_poster_final.png)

## Dawn Chorus Animation

<img src="outputs/nz_dawn_wave_frequency.gif" alt="NZ Dawn Wave" width="700" />

**[Download GIF](outputs/nz_dawn_wave_frequency.gif)** · **[Download MP4](outputs/nz_dawn_wave_frequency.mp4)**

## Data
- Source: GBIF Occurrence API
- Query: country=NZ + taxonKey=212 (Aves) + mediaType=Sound + coordinates
- ~12,500 records available

## How to reproduce

```bash
pip install -r requirements.txt
python scripts/sample_pipeline.py
python scripts/nz_data_pipeline.py
python scripts/poster_final.py
python scripts/hex_and_animation.py
```

## Key patterns (from sample)
- Clear dawn window (05:00–09:00) dominates the circadian clock
- Top species: Anthornis melanura (bellbird), Prosthemadera novaeseelandiae (tūī), Ninox novaeseelandiae (ruru)
- Mean dominant frequency ~3.6 kHz (family-level traits)

Made for exploring how Aotearoa sounds.
