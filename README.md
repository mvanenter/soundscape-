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

## Data
- Source: GBIF Occurrence API
- Query: country=NZ + taxonKey=212 (Aves) + mediaType=Sound + coordinates
- ~12,500 records available

## How to reproduce

```bash
pip install -r requirements.txt
python scripts/sample_pipeline.py
python scripts/visualize.py
python scripts/interactive_map.py
```

## Key patterns (from sample)
- Clear dawn window (05:00–09:00) dominates the circadian clock
- Top species: Anthornis melanura (bellbird), Prosthemadera novaeseelandiae (tūī), Ninox novaeseelandiae (ruru)

Made for exploring how Aotearoa sounds.
