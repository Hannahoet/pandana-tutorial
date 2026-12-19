# How far is the nearest pharmacy? Accessibility with pandana

A short GIS tutorial that introduces [`pandana`](https://udst.github.io/pandana/), a Python library for fast network analysis on street networks. The example: **for every street in Graz, how far is the walk to the nearest pharmacy?**

![Walking distance to the nearest pharmacy in Graz](figures/pharmacy_map_10min.png)

## About the tutorial

Distances in a city are measured along streets and paths, not in a straight line. `pandana` calculates these network distances for *every* node of a street network in seconds.

In this tutorial we:

1. download the walking network and all pharmacies of Graz from OpenStreetMap,
2. build a `pandana` network from the streets,
3. ask `pandana` for the walking distance to the nearest pharmacy from every street intersection,
4. show the result as a map, with a slider for the walking time.

The notebook explains each step in more detail, so you can also just read it from top to bottom.

## Data

- **Source:** [OpenStreetMap](https://www.openstreetmap.org/) (© OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright))
- **Walking network:** all walkable streets and paths within 3 km of Hauptplatz, Graz (`network_type="walk"`)
- **Pharmacies:** all features tagged `amenity=pharmacy` in the same area
- **How it is loaded:** live from OpenStreetMap with [`osmnx`](https://osmnx.readthedocs.io/) when the notebook runs. No data files are stored in this repository, so you need an internet connection, and the numbers can change slightly as OpenStreetMap is updated.

## The code

Everything is in one [marimo](https://marimo.io/) notebook, `tutorial.py`. The cells run in this order:

| Step | What happens |
|---|---|
| **1. Get the data** | `osmnx` downloads the walking network (nodes and edges) and the pharmacies. Pharmacies mapped as buildings are reduced to their centroid. An overview map is exported to `figures/`. |
| **2. Build the network** | `pandana.Network(...)` is created from the node coordinates, the edge start and end nodes, and the edge length in metres. |
| **3. Nearest pharmacy** | `net.set_pois(...)` places the pharmacies on the network, and `net.nearest_pois(...)` returns the walking distance to the nearest one for every node. |
| **4. Map** | A slider sets the walking time (5 to 20 minutes, at about 80 m per minute). Each street segment is coloured with the mean distance of its two end nodes. The map is also saved to `figures/`. |

Two details worth knowing:

- Moving the slider does **not** re-run `pandana`. The distances are computed once in step 3, and the slider only changes where the colour scale ends.
- The search radius in `nearest_pois` (2,000 m) is intentionally larger than the slider maximum (1,600 m), so nodes with no pharmacy in range can never look reachable.

## How to run

You need [uv](https://docs.astral.sh/uv/). It installs the correct Python version (3.14) and all packages automatically, so you do not need to set up anything else.

```bash
# 1. Clone the repository
git clone https://github.com/Hannahoet/pandana-tutorial.git
cd pandana-tutorial

# 2. Install Python and all packages (reads pyproject.toml and uv.lock)
uv sync

# 3. Open the notebook in marimo
uv run marimo edit tutorial.py
```

The first run takes a little longer, because the data is downloaded from OpenStreetMap. 

## Repository contents

```
pandana-tutorial/
├── tutorial.py        # the marimo notebook
├── pyproject.toml     # dependencies (used by uv)
├── uv.lock            # exact package versions
├── figures/           # maps exported by the notebook
└── README.md
```

## Things to watch out for

- Pharmacies missing in OpenStreetMap make an area look worse served than it is.
- The walking speed of 80 m/min is an assumption and ignores hills, age and mobility.
- Streets near the border of the area look badly served, because pharmacies just outside it were not downloaded.
- The analysis measures the street network, not where people actually live.