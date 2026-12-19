import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    # importing libraries
    import marimo as mo
    import osmnx as ox
    import pandana
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap, Normalize
    from matplotlib.cm import ScalarMappable

    return (
        LinearSegmentedColormap,
        Normalize,
        ScalarMappable,
        mo,
        ox,
        pandana,
        plt,
    )


@app.cell
def _(mo):
    mo.md("""
    # How far is the nearest pharmacy? Accessibility with pandana

    ### What is pandana?

    `pandana` ("Pandas Network Analysis") is a Python library for analysing **street networks**. It is built to answer questions about **access** along real routes: how far is the nearest shop, school or stop? How many cafés are within a 10-minute walk?

    - **Network distance, not straight-line distance:** a pharmacy on the other side of the river is *not* close.
    - **Fast:** it answers the question for every point of a network with thousands of nodes in seconds.
    - **Pandas-friendly:** results come back as pandas objects, so they are easy to analyse and plot.

    ### What we do in this tutorial

    **The question:** *Wherever you stand in Graz, how far do you have to walk to the nearest pharmacy?*

    1. Download the walking network and all pharmacies from OpenStreetMap (with `osmnx`)
    2. Build a pandana network from the streets
    3. Ask pandana for the distance to the nearest pharmacy, for every street intersection at once
    4. Show the result as a map, with a slider for the walking time
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Step 1: Get the data

    Pandana does not download anything itself, so we load two things from OpenStreetMap (OSM) with `osmnx`:

    - **The walking network:** all streets, paths and stairways that people can walk on, in a square of 6 × 6 km around Hauptplatz. It consists of **nodes** (intersections and bends) and **edges** (the street segments between them).
    - **The pharmacies:** all OSM features tagged `amenity=pharmacy` in the same area.

    Pharmacies can be mapped as points or as building outlines, so we reduce each one to its centroid. That way they are all points.
    """)
    return


@app.cell
def _(ox):
    # Center of the area (Hauptplatz, Graz) as (latitude, longitude)
    CENTER = (47.0707, 15.4395)
    RADIUS = 3000  # metres

    # Walking network: nodes = intersections, edges = street segments
    G = ox.graph_from_point(CENTER, dist=RADIUS, network_type="walk")
    nodes, edges = ox.graph_to_gdfs(G)
    edges = edges.reset_index()  # turns u, v, key into columns (pandana needs u and v)

    # All pharmacies in the same area
    pharmacies = ox.features_from_point(
        CENTER, tags={"amenity": "pharmacy"}, dist=RADIUS
    )

    # some pharmacies are building outlines, so we take the centroid to get points
    pts = pharmacies.to_crs(32633).centroid.to_crs(4326)
    return edges, nodes, pts


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Overview map of the data:
    """)
    return


@app.cell
def _(edges, mo, nodes, plt, pts):
    from matplotlib.patches import Polygon as _Polygon
    from pathlib import Path as _Path

    _e = edges.to_crs(32633)
    _p = pts.to_crs(32633)

    _bg = "#ffffff"
    _fg = "#111827"
    _grey = "#6b7280"

    _fig, _ax = plt.subplots(figsize=(8, 8), facecolor=_bg)
    _fig.subplots_adjust(left=0.03, right=0.84, top=0.88, bottom=0.06)
    _ax.set_facecolor(_bg)

    _e.plot(ax=_ax, linewidth=0.5, color="#999999", zorder=2)

    _ph = _ax.scatter(
        _p.x, _p.y, c="#dc2626", edgecolors="white", linewidths=0.8,
        marker="P", s=70, label="Pharmacy", zorder=5,
    )

    _xmin, _xmax = _ax.get_xlim()
    _ymin, _ymax = _ax.get_ylim()
    _sx = _xmin + (_xmax - _xmin) * 0.02
    _sy = _ymin + (_ymax - _ymin) * 0.005
    _ax.plot([_sx, _sx + 1000], [_sy, _sy], color="white", lw=7,
             solid_capstyle="butt", zorder=6)
    _ax.plot([_sx, _sx + 1000], [_sy, _sy], color=_fg, lw=3,
             solid_capstyle="butt", zorder=7)
    _ax.text(_sx + 500, _sy + (_ymax - _ymin) * 0.012, "1 km", ha="center",
             va="bottom", fontsize=9, color=_fg, zorder=7,
             bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))

    _ax.apply_aspect()
    _pos = _ax.get_position()

    _cx = _pos.x1 + 0.07
    _base = _pos.y1 - 0.09
    _tip, _notch, _w = _base + 0.05, _base + 0.017, 0.018

    _fig.add_artist(_Polygon(
        [(_cx, _tip), (_cx - _w, _base), (_cx, _notch)],
        closed=True, facecolor=_fg, edgecolor=_fg, linewidth=1,
        transform=_fig.transFigure,
    ))
    _fig.add_artist(_Polygon(
        [(_cx, _tip), (_cx + _w, _base), (_cx, _notch)],
        closed=True, facecolor="white", edgecolor=_fg, linewidth=1,
        transform=_fig.transFigure,
    ))
    _fig.text(_cx, _tip + 0.008, "N", color=_fg, ha="center", va="bottom",
              fontsize=13, fontweight="bold")

    _fig.legend(
        handles=[_ph],
        loc="upper center",
        bbox_to_anchor=(_cx, _base - 0.04),
        frameon=False,
        labelcolor=_fg,
        markerscale=1.2,
    )

    _ax.set_title("The data: walking network and pharmacies",
                  color=_fg, fontsize=14, loc="left", pad=26)
    _ax.text(0, 1.015, "Streets and pharmacies in Graz, taken from OpenStreetMap.",
             transform=_ax.transAxes, fontsize=10, color=_grey, va="bottom")
    _ax.text(0, -0.01, "Data: © OpenStreetMap contributors", transform=_ax.transAxes,
             fontsize=8, color=_grey, va="top")

    _ax.set_xticks([])
    _ax.set_yticks([])
    _ax.set_xlabel("")
    _ax.set_ylabel("")
    for _s in _ax.spines.values():
        _s.set_edgecolor(_fg)
        _s.set_linewidth(1.2)

    # export map
    _out = _Path("figures")
    _out.mkdir(exist_ok=True)
    _fig.savefig(
        _out / "overview_map.png",
        dpi=200, bbox_inches="tight", facecolor=_fig.get_facecolor(),
    )

    mo.vstack(
        [
            mo.md(
                f"The network has **{len(nodes):,} nodes** (street intersections) and "
                f"**{len(edges):,} edges** (street segments). "
                f"OSM contains **{len(pts)} pharmacies** in this area."
            ),
            _fig,
        ]
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Step 2: Build the pandana network

    Now we hand the streets to pandana. It needs the network as plain tables:

    - **Nodes:** the `x` and `y` coordinates of every intersection
    - **Edges:** which two nodes each street segment connects (`u` → `v`)
    - **Edge weights:** the "cost" of travelling along a segment. Here that is its `length` in metres, so all distances will be walking distances.

    When the network is created, pandana pre-computes a data structure (a *contraction hierarchy*) that makes the later distance queries fast. This is the reason it can answer questions for thousands of nodes in seconds.
    """)
    return


@app.cell
def _(edges, nodes, pandana):
    # Build the pandana network from the OSMnx tables:
    # node coordinates, edge start/end nodes, and edge weights (length in metres)
    net = pandana.Network(
        nodes["x"],
        nodes["y"],
        edges["u"],
        edges["v"],
        edges[["length"]],
        twoway=False, # OSMnx walking graphs already contain both directions of every street
    )
    return (net,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Step 3: Ask pandana for the nearest pharmacy

    Two lines do all the work:

    1. **`set_pois`** puts the pharmacies onto the network. Each pharmacy is snapped to its closest street node. We tell pandana how far to search (2,000 m) and how many pharmacies to keep per node (1, the nearest).
    2. **`nearest_pois`** returns, for **every node** of the network, the walking distance to the nearest pharmacy.

    The result `dist` is a table with one value per node. Nodes with no pharmacy within 2,000 m get the value 2,000.
    """)
    return


@app.cell
def _(net, pts):
    # Search radius in metres:
    # deliberately above slider maximum (20 min x 80 m/min = 1,600 m), so "too far" nodes never look reachable
    MAX_DIST = 2000

    # putting the pharmacies on the network (each is snapped to its nearest node)
    net.set_pois("pharmacy", MAX_DIST, 1, pts.x, pts.y)

    # For EVERY node: walking distance to the nearest pharmacy, in one call
    nearest = net.nearest_pois(MAX_DIST, "pharmacy", num_pois=1)
    dist = nearest[1]  # column 1 = the nearest pharmacy
    return (dist,)


@app.cell
def _(mo):
    mo.md("""
    ## Step 4: Show the result on a map

    Use the slider to choose a walking time. We assume about 80 m per minute (roughly 4.8 km/h), so 10 minutes = 800 m. The slider sets where the colour scale ends: streets with a pharmacy closer than that limit are shaded from dark to light, and everything farther away gets the lightest colour.
    """)
    return


@app.cell
def _(mo):
    # Walking time in minutes; the map below updates whenever the slider moves
    minutes = mo.ui.slider(5, 20, step=5, value=10, label="Walking time (minutes)")
    minutes
    return (minutes,)


@app.cell
def _(minutes):
    limit = minutes.value * 80  # metres
    return (limit,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### How to read the following map

    Imagine standing on any street in Graz. The colour shows how far you would have to walk to the **nearest pharmacy**:

    - **Dark orange:** a pharmacy is very close
    - **Light orange:** the nearest pharmacy is far away. The scale ends at the walking time you chose with the slider (10 minutes = 800 m) and everything beyond that limit gets the lightest colour.
    - **Crosses:** the pharmacies

    Pandana gives us one distance per **node** (intersection). To colour whole streets, each street segment gets the average of its two end nodes.
    """)
    return


@app.cell
def _(
    LinearSegmentedColormap,
    Normalize,
    ScalarMappable,
    dist,
    edges,
    limit,
    minutes,
    mo,
    plt,
    pts,
):
    from matplotlib.patches import Polygon as _Polygon
    from pathlib import Path as _Path

    _share = (dist <= limit).mean() * 100

    # each street segment gets the mean walking distance of its two end nodes
    _e = edges.assign(
        d=((edges["u"].map(dist) + edges["v"].map(dist)) / 2).clip(upper=limit)
    ).to_crs(32633)
    _e = _e.sort_values("d", ascending=False)  
    _p = pts.to_crs(32633)

    _bg = "#ffffff"
    _fg = "#111827"
    _grey = "#6b7280"
    _cmap = LinearSegmentedColormap.from_list("walk", ["#7f2704", "#f16913", "#fdae6b"])

    _fig, _ax = plt.subplots(figsize=(8, 8), facecolor=_bg)
    _ax.set_facecolor(_bg)

    _e.plot(ax=_ax, column="d", cmap=_cmap, vmin=0, vmax=limit, linewidth=0.7, zorder=2)

    _ph = _ax.scatter(
        _p.x, _p.y, c=_fg, edgecolors="white", linewidths=0.8,
        marker="P", s=70, label="Pharmacy", zorder=5,
    )

    _xmin, _xmax = _ax.get_xlim()
    _ymin, _ymax = _ax.get_ylim()
    _sx = _xmin + (_xmax - _xmin) * 0.02
    _sy = _ymin + (_ymax - _ymin) * 0.005
    _ax.plot([_sx, _sx + 1000], [_sy, _sy], color="white", lw=7,
             solid_capstyle="butt", zorder=6)
    _ax.plot([_sx, _sx + 1000], [_sy, _sy], color=_fg, lw=3,
             solid_capstyle="butt", zorder=7)
    _ax.text(_sx + 500, _sy + (_ymax - _ymin) * 0.012, "1 km", ha="center",
             va="bottom", fontsize=9, color=_fg, zorder=7,
             bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))

    _sm = ScalarMappable(norm=Normalize(0, limit), cmap=_cmap)
    _cb = _fig.colorbar(_sm, ax=_ax, shrink=0.6, pad=0.02, extend="max")
    _cb.set_label("Distance to nearest pharmacy (m)", color=_fg)
    _cb.ax.yaxis.set_tick_params(color=_fg, labelcolor=_fg)
    _cb.outline.set_edgecolor("#9ca3af")

    _pos = _cb.ax.get_position()
    _fig.legend(
        handles=[_ph],
        loc="upper center",
        bbox_to_anchor=((_pos.x0 + _pos.x1) / 2, _pos.y0 - 0.02),
        frameon=False,
        labelcolor=_fg,
        markerscale=1.2,
    )

    _cx = (_pos.x0 + _pos.x1) / 2   
    _base = _pos.y1 + 0.04          
    _tip, _notch, _w = _base + 0.05, _base + 0.017, 0.018

    _fig.add_artist(_Polygon(
        [(_cx, _tip), (_cx - _w, _base), (_cx, _notch)],
        closed=True, facecolor=_fg, edgecolor=_fg, linewidth=1,
        transform=_fig.transFigure,
    ))
    _fig.add_artist(_Polygon(
        [(_cx, _tip), (_cx + _w, _base), (_cx, _notch)],
        closed=True, facecolor="white", edgecolor=_fg, linewidth=1,
        transform=_fig.transFigure,
    ))
    _fig.text(_cx, _tip + 0.008, "N", color=_fg, ha="center", va="bottom",
              fontsize=13, fontweight="bold")


    _ax.set_title(f"How far is the nearest pharmacy? (up to {minutes.value} min walk)",
                  color=_fg, fontsize=14, loc="left", pad=26)
    _ax.text(0, 1.015, "Walking distance from every street to the nearest pharmacy.",
             transform=_ax.transAxes, fontsize=10, color=_grey, va="bottom")
    _ax.text(0, -0.01, "Data: © OpenStreetMap contributors", transform=_ax.transAxes,
             fontsize=8, color=_grey, va="top")

    _ax.set_xticks([])
    _ax.set_yticks([])
    _ax.set_xlabel("")
    _ax.set_ylabel("")
    for _s in _ax.spines.values():
        _s.set_edgecolor(_fg)
        _s.set_linewidth(1.2)

    # export map
    _out = _Path("figures")
    _out.mkdir(exist_ok=True)
    _fig.savefig(
        _out / f"pharmacy_map_{minutes.value}min.png",
        dpi=200, bbox_inches="tight", facecolor=_fig.get_facecolor(),
    )

    mo.vstack(
        [
            mo.md(
                f"**{_share:.0f} %** of the network is within a "
                f"{minutes.value}-minute walk of a pharmacy."
            ),
            _fig,
        ]
    )
    return


@app.cell
def _(mo):
    mo.md("""
    ### Things to watch out for

    - **OSM completeness:** pharmacies missing in OpenStreetMap make areas look worse served than they are
    - **Walking speed is an assumption:** 80 m/min ignores hills, age and mobility
    - **Edge effects:** streets near the border of the area look badly served, because pharmacies just outside the area were not downloaded
    - **Nodes are not people:** the map shows the street network, not where residents actually live
    - **Distance is not the whole story:** opening hours, queues and which pharmacy someone prefers are not part of the analysis

    ### Take-away

    Once the network is built, pandana answers "how far is the nearest pharmacy?" for **every** street intersection with a single call, in seconds. The same approach works for any kind of destination, such as shops, schools or bus stops and pandana can also count how many are within walking distance.
    """)
    return


if __name__ == "__main__":
    app.run()
