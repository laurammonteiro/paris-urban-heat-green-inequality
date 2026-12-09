# 🌍 Paris Urban Heat & Green Space Inequality

**Who lives in Paris's heat islands?** An analysis of summer surface temperature, green space and income across 870 Paris neighbourhoods (INSEE IRIS), using 20 cloud-free Landsat summer scenes from 2015–2025.

📄 **[Read the full report → REPORT.md](REPORT.md)**

![Income, green space and heat across Paris](figures/03_three_maps.png)

---

## 🔎 Key findings

- **Heat in Paris is not associated with income.** Spearman ρ = 0.02 (95% CI −0.05 to 0.09) between median income and relative summer surface temperature.
- **Heat is strongly associated with green space.** Each extra 10 percentage points of green space within 300 m is associated with surfaces **~0.5–0.7 °C cooler**, robust to controls for income and location and to a spatial error model. The least-green fifth of neighbourhoods is **1.3 °C hotter** than the greenest fifth.
- **Heat follows urban form.** The hottest areas are the dense, mineral core (9e, 3e, 2e, 10e, 11e), and the pattern is stable across summers (median rank correlation between scenes 0.88).
- **Priority areas:** 46 neighbourhoods are both in the hottest quarter and the lowest-income quarter, concentrated in the 18e, 20e, 10e, 11e and 13e. These are natural first targets for greening.
- The starting hypothesis (low-income areas are hotter) was **tested and rejected**; see the report for the discussion.

## 📐 Methods

Bootstrap confidence intervals and permutation tests · OLS with robust and cluster-robust standard errors · spatial autocorrelation (Moran's I) · spatial error regression (PySAL) · PCA · k-means clustering · bootstrap uncertainty for rankings · satellite remote sensing (Landsat 8/9 Collection 2 Level-2, cloud-masked).

These methods apply the coursework of the **MITx MicroMasters program in Statistics and Data Science** (Probability; Fundamentals of Statistics; Machine Learning with Python).

## 📂 Repository structure

```
notebook/
  01_data_preparation.ipynb          build the IRIS-level dataset
  02_land_surface_temperature.ipynb  satellite heat per IRIS (Landsat, needs internet)
  03_exploration_maps.ipynb          maps and arrondissement summary
  04_statistical_inference.ipynb     correlations, regression, spatial models
  05_machine_learning.ipynb          PCA, clustering, priority areas, rankings
scripts/
  paris_heat.py                      shared data, statistics and plotting functions
  lst_landsat.py                     Landsat search, cloud masking and zonal statistics
data/                                raw inputs
data/processed/                      analysis dataset and every results table
figures/                             all figures (PNG)
REPORT.md                            written report
```

Every notebook opens in Google Colab and runs top to bottom. Notebooks 03–05 read the processed data, so they don't need to rerun the satellite step.

## 🗃️ Data

| Dataset | Source |
|---|---|
| Median disposable income and poverty rate per IRIS, 2018 | [INSEE – FiLoSoFi](https://www.insee.fr/en/statistiques/6443358) |
| IRIS boundaries | IGN / INSEE (`data/iris.geojson`) |
| Green spaces | [opendata.paris.fr – espaces verts](https://opendata.paris.fr/explore/dataset/espaces_verts/) |
| Cooling zones (*îlots de fraîcheur*) | [opendata.paris.fr – îlots de fraîcheur](https://opendata.paris.fr/explore/dataset/ilots-de-fraicheur-espaces-verts-frais/) |
| Arrondissement boundaries | [opendata.paris.fr – arrondissements](https://opendata.paris.fr/explore/dataset/arrondissements/) |
| Land surface temperature | USGS Landsat 8/9 Collection 2 Level-2, via [Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2) |

## 🧰 Tools

Python (pandas, GeoPandas, NumPy, SciPy, statsmodels, scikit-learn, PySAL/spreg, rasterio, pystac-client) · Google Colab · GitHub

## 🙋 About the author

**Laura Monteiro**: financial analyst and founder of Athenas Finance, a consultancy for small and medium-sized businesses. Background in public policy (Universidade de Brasília) and quantitative methods (MITx MicroMasters coursework in Statistics and Data Science). Focused on urban climate resilience and social inclusion in cities.

🌎 [linkedin.com/in/laurammonteiro](https://linkedin.com/in/laurammonteiro)
