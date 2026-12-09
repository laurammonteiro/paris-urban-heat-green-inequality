"""
Shared functions for the Paris Urban Heat & Green Space Inequality project.

All notebooks import from here, so every step (data building, statistics,
figures) is defined once and used the same way everywhere.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data"
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"
CRS = 2154                      # Lambert-93: metric projection for France (areas in m²)
NOTRE_DAME = (2.3499, 48.8530)  # city-centre reference point (lon, lat)
BUFFER_M = 300                  # walking-distance buffer (WHO green-space access guideline)

PROCESSED.mkdir(parents=True, exist_ok=True)
FIGURES.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
    "axes.spines.top": False, "axes.spines.right": False,
})

# Categorical colours (fixed order) and sequential colour maps used across figures
PALETTE = ["#f47230", "#f2a600", "#257de0", "#00b894", "#ee7fac"]
BLUE, BLUE_LIGHT, BLUE_DARK = "#257de0", "#84b9f3", "#1757ac"


# ----------------------------------------------------------------------------
# Data loading and dataset construction
# ----------------------------------------------------------------------------
def load_raw():
    """Load the four raw datasets, projected to Lambert-93."""
    iris = gpd.read_file(RAW / "iris.geojson").to_crs(CRS)
    arr = gpd.read_file(RAW / "arrondissements.geojson").to_crs(CRS)
    green = gpd.read_file(RAW / "espaces_verts.geojson").to_crs(CRS)
    cool = gpd.read_file(RAW / "ilots_de_fraicheur.geojson").to_crs(CRS)
    income = pd.read_csv(RAW / "income_paris_2018.csv", sep=";", dtype={"IRIS": str})
    arr["c_ar"] = arr["c_ar"].astype(int)
    return iris, arr, green, cool, income


def pct_covered(zones, target_union):
    """% of each zone's area covered by target_union."""
    zones = gpd.GeoSeries(zones)
    return (zones.intersection(target_union).area / zones.area * 100).values


def build_iris_dataset():
    """
    One row per inhabited Paris IRIS with:
    income, poverty rate, arrondissement, green/cooling cover (inside and within 300 m),
    distance to the centre.
    """
    iris, arr, green, cool, income = load_raw()

    iris = iris[iris["code_iris"].str.startswith("751")]
    df = iris.merge(income, left_on="code_iris", right_on="IRIS", how="inner")
    df = df.rename(columns={"DISP_MED18": "median_income", "DISP_TP6018": "poverty_rate"})
    df = df[["code_iris", "nom_iris", "median_income", "poverty_rate", "geometry"]].reset_index(drop=True)

    # One arrondissement per IRIS, using a point guaranteed to lie inside the polygon
    pts = df.copy()
    pts["geometry"] = df.geometry.representative_point()
    pts = gpd.sjoin(pts, arr[["c_ar", "geometry"]], how="left", predicate="within")
    df["arrondissement"] = pts["c_ar"].astype(int).values

    green_union = green.geometry.make_valid().union_all()
    cool_union = cool.geometry.make_valid().union_all()
    buf = df.geometry.buffer(BUFFER_M)
    df["green_300m"] = pct_covered(buf, green_union)
    df["cool_300m"] = pct_covered(buf, cool_union)
    df["green_inside"] = pct_covered(df.geometry, green_union)
    df["cool_inside"] = pct_covered(df.geometry, cool_union)

    df["log_income"] = np.log(df["median_income"])
    centre = gpd.GeoSeries(gpd.points_from_xy([NOTRE_DAME[0]], [NOTRE_DAME[1]]), crs=4326).to_crs(CRS).iloc[0]
    df["dist_centre_km"] = df.geometry.centroid.distance(centre) / 1000
    df["area_ha"] = df.geometry.area / 1e4
    return df, arr, green_union, cool_union


def load_dataset(with_lst=True):
    """Load the processed IRIS dataset (built by notebooks 01 and 02)."""
    df = gpd.read_file(PROCESSED / "iris_dataset.gpkg")
    arr = gpd.read_file(PROCESSED / "arrondissements.gpkg")
    lst_file = PROCESSED / "lst_iris.csv"
    if with_lst and lst_file.exists():
        lst = pd.read_csv(lst_file, dtype={"code_iris": str})
        df = df.merge(lst, on="code_iris", how="left")
    return df, arr


# ----------------------------------------------------------------------------
# Statistics
# ----------------------------------------------------------------------------
def spearman(x, y):
    return stats.spearmanr(x, y).statistic


def bootstrap_ci(x, y, rng, B=2000, func=spearman):
    """95% percentile bootstrap CI for func(x, y), resampling observations."""
    x, y = np.asarray(x), np.asarray(y)
    n = len(x)
    reps = [func(x[i], y[i]) for i in (rng.integers(0, n, n) for _ in range(B))]
    return np.percentile(reps, [2.5, 97.5])


def permutation_p(x, y, rng, B=5000, func=spearman):
    """Two-sided permutation p-value for func(x, y) under 'no association'."""
    x, y = np.asarray(x), np.asarray(y)
    obs = func(x, y)
    null = np.array([func(rng.permutation(x), y) for _ in range(B)])
    return (np.sum(np.abs(null) >= abs(obs)) + 1) / (B + 1)


def knn_neighbours(gdf, k=8):
    """Indices of each feature's k nearest neighbours (by centroid)."""
    from sklearn.neighbors import NearestNeighbors
    xy = np.column_stack([gdf.geometry.centroid.x, gdf.geometry.centroid.y])
    _, idx = NearestNeighbors(n_neighbors=k + 1).fit(xy).kneighbors(xy)
    return idx[:, 1:]


def morans_i(values, nbrs, rng, B=999):
    """Moran's I with row-standardised kNN weights; one-sided permutation p-value."""
    z = np.asarray(values, float) - np.mean(values)
    stat = lambda v: (v * v[nbrs].mean(axis=1)).sum() / (v ** 2).sum()
    obs = stat(z)
    null = np.array([stat(rng.permutation(z)) for _ in range(B)])
    return obs, (np.sum(null >= obs) + 1) / (B + 1)


# ----------------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------------
def save(fig, name):
    """Save a figure to /figures as PNG."""
    fig.savefig(FIGURES / f"{name}.png")


def choropleth(df, column, arr, title, label, cmap="Reds", clip=True, ax=None, fmt=None):
    """IRIS map with arrondissement outlines and numbers; grey = no data."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 7.5))
    else:
        fig = ax.figure
    arr.plot(ax=ax, color="#eeeeee", linewidth=0)
    kw = {}
    if clip:
        lo, hi = df[column].quantile([0.02, 0.98])
        if cmap in ("RdBu_r", "RdBu", "coolwarm"):         # diverging: centre the scale on 0
            m = max(abs(lo), abs(hi)); lo, hi = -m, m
        kw = dict(vmin=lo, vmax=hi)
    df.plot(column=column, cmap=cmap, legend=True, ax=ax, linewidth=0,
            legend_kwds={"label": label, "shrink": 0.6}, **kw)
    arr.boundary.plot(ax=ax, color="black", linewidth=0.6)
    for _, r in arr.iterrows():
        c = r.geometry.representative_point()
        ax.annotate(str(r["c_ar"]), (c.x, c.y), ha="center", fontsize=8)
    ax.set_title(title, fontsize=13)
    ax.axis("off")
    return fig, ax
