"""
Land surface temperature (LST) per IRIS from Landsat 8/9 Collection 2 Level-2.

Data: Microsoft Planetary Computer, collection 'landsat-c2-l2' (free, no account needed).
For every clear summer scene over Paris:
  1. read the surface-temperature band (lwir11) for the Paris window,
  2. mask cloud, cloud shadow, dilated cloud and water pixels with the QA_PIXEL band,
  3. convert to °C  (DN * 0.00341802 + 149.0 K  − 273.15),
  4. average the pixels falling inside each IRIS.
"""
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds

STAC_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
PARIS_BBOX = (2.22, 48.81, 2.47, 48.91)          # lon/lat
QA_MASK_BITS = [1, 3, 4, 7]                       # dilated cloud, cloud, cloud shadow, water
SCALE, OFFSET = 0.00341802, 149.0


def search_scenes(years=range(2015, 2026), months=(6, 7, 8), max_cloud=30):
    import pystac_client, planetary_computer
    cat = pystac_client.Client.open(STAC_URL, modifier=planetary_computer.sign_inplace)
    items = []
    for y in years:
        search = cat.search(
            collections=["landsat-c2-l2"], bbox=PARIS_BBOX,
            datetime=f"{y}-{months[0]:02d}-01/{y}-{months[-1]:02d}-31",
            query={"eo:cloud_cover": {"lt": max_cloud}, "platform": {"in": ["landsat-8", "landsat-9"]}},
        )
        items += list(search.items())
    return items


def scene_iris_means(item, iris_gdf, min_clear=0.9):
    """Mean LST (°C) per IRIS for one scene; None if Paris is not clear enough."""
    with rasterio.open(item.assets["lwir11"].href) as src:
        bounds = transform_bounds("EPSG:4326", src.crs, *PARIS_BBOX)
        win = from_bounds(*bounds, transform=src.transform).round_offsets().round_lengths()
        st = src.read(1, window=win).astype("float32")
        transform = src.window_transform(win)
        crs = src.crs
    with rasterio.open(item.assets["qa_pixel"].href) as q:
        qa = q.read(1, window=win)

    bad = np.zeros(qa.shape, bool)
    for b in QA_MASK_BITS:
        bad |= (qa >> b) & 1 == 1
    bad |= st == 0                                     # fill value

    shapes = iris_gdf.to_crs(crs)
    labels = rasterize(((g, i + 1) for i, g in enumerate(shapes.geometry)),
                       out_shape=st.shape, transform=transform, fill=0, dtype="int32")
    inside = labels > 0
    clear_share = 1 - bad[inside].mean()
    if clear_share < min_clear:
        return None, clear_share

    temp_c = st * SCALE + OFFSET - 273.15
    ok = inside & ~bad
    n = len(iris_gdf)
    sums = np.bincount(labels[ok], weights=temp_c[ok], minlength=n + 1)[1:]
    counts = np.bincount(labels[ok], minlength=n + 1)[1:]
    with np.errstate(invalid="ignore", divide="ignore"):
        means = np.where(counts >= 3, sums / counts, np.nan)
    return means, clear_share


def build_lst_table(iris_gdf, items, verbose=True):
    """Long table: one row per (scene, IRIS) with mean LST in °C."""
    rows, log = [], []
    for it in sorted(items, key=lambda i: i.datetime):
        try:
            means, clear = scene_iris_means(it, iris_gdf)
        except Exception as e:                        # skip unreadable scenes, but report them
            log.append((it.id, "error", str(e)[:80]))
            continue
        status = "used" if means is not None else f"rejected ({clear:.0%} clear)"
        log.append((it.id, status, f"{clear:.0%}"))
        if verbose:
            print(f"{it.datetime:%Y-%m-%d} {it.properties['platform']:<10} {status}")
        if means is not None:
            rows.append(pd.DataFrame({
                "scene": it.id, "date": it.datetime.date(), "platform": it.properties["platform"],
                "code_iris": iris_gdf["code_iris"].values, "lst_c": means,
            }))
    return pd.concat(rows, ignore_index=True), pd.DataFrame(log, columns=["scene", "status", "detail"])


def summarise(long):
    """
    Per-IRIS summary:
      lst_mean_c        mean summer LST across all clear scenes
      lst_anom_c        mean difference from the city-wide average on the same day
                        (removes day-to-day weather; the main 'relative heat' measure)
      lst_hot_anom_c    same anomaly, but only on the hottest third of scenes (heatwave-like days)
    """
    long = long.copy()
    long["city_mean"] = long.groupby("scene")["lst_c"].transform("mean")
    long["anom"] = long["lst_c"] - long["city_mean"]
    hot_cut = long.groupby("scene")["city_mean"].first().quantile(2 / 3)
    hot = long[long["city_mean"] >= hot_cut]
    out = long.groupby("code_iris").agg(lst_mean_c=("lst_c", "mean"), lst_anom_c=("anom", "mean"),
                                        n_scenes=("lst_c", "count"))
    out["lst_hot_anom_c"] = hot.groupby("code_iris")["anom"].mean()
    return out.reset_index()
