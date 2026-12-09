# 🌍 Paris Urban Heat & Green Space Inequality

A data-driven exploration of how green space distribution and income disparities influence exposure to urban heat in Paris.

This project combines open geospatial data, socioeconomic indicators, and climate-relevant metrics to map and measure environmental inequality across the city's 20 arrondissements. The goal is to identify vulnerable communities and support more equitable urban planning.

---

## 📌 Project Objectives

- Quantify green space per arrondissement
- Compare green coverage to median disposable income and poverty rate
- Map urban cooling zones ("îlots de fraîcheur") across Paris
- Explore lived experience through field visits to selected neighborhoods
- Support public awareness of climate inequality in urban environments

---

## 🗺️ Why This Matters

Urban heat is often assumed to fall hardest on low-income communities with limited access to green or shaded areas. Paris, like many cities, is experiencing more frequent heatwaves, so it matters to test that assumption with data, identify the areas most at risk, and design better resilience strategies.

---

## 🔎 Key Findings (notebook 02)

Analysis at the level of ~870 inhabited IRIS (INSEE neighbourhood units), not just the 20 arrondissements:

- **The starting hypothesis was not supported.** Lower-income IRIS have slightly *more* green and cooling space within 300 m, not less (Spearman ρ ≈ −0.23 for green space, ≈ −0.12 for cooling zones; bootstrap 95% CIs exclude zero; permutation p < 0.001).
- **Location explains it.** Once distance to the city centre is controlled for, income no longer predicts access (regression with arrondissement-clustered standard errors). Green space follows Paris's centre–edge urban form more than its income map.
- **Strong spatial clustering** (Moran's I ≈ 0.4 for green/cooling cover, ≈ 0.7 for income), so neighbouring areas are not independent observations.
- **PCA** shows that income and green access vary independently, so any combined vulnerability index involves a value judgement. An equal-weight index is used and stated explicitly.
- **K-means** identifies three neighbourhood types. A **bootstrap** of the arrondissement ranking shows the extremes are robust (10e, 2e, 9e most vulnerable; 7e, 16e least) but the middle ranks are not.
- **Next step:** replace green cover (a proxy) with satellite land-surface temperature during heatwaves, and add housing and age-structure data.

## 📐 Methods

Statistical inference (bootstrap confidence intervals, permutation tests), OLS regression with robust and clustered standard errors, spatial autocorrelation (Moran's I), PCA and k-means clustering, applying methods from the **MITx MicroMasters in Statistics and Data Science**.

---

## 📂 Folder Structure

/data → Cleaned and raw CSV/GeoJSON files
/notebook → 01: data loading, cleaning and maps · 02: statistical analysis and machine learning
/scripts → Modular Python scripts (e.g., merge, metrics)
/figures → Maps, charts, and visual assets

---

## 🗃️ Datasets Used

| Dataset                        | Source & Description                                   |
|-------------------------------|--------------------------------------------------------|
| `espaces_verts.geojson`       | [opendata.paris.fr](https://opendata.paris.fr/explore/dataset/espaces_verts/export/) – Green space polygons in Paris |
| `ilots_de_fraicheur.geojson`  | [opendata.paris.fr](https://opendata.paris.fr/explore/dataset/ilots-de-fraicheur-espaces-verts-frais/) – Urban cooling zones |
| `arrondissements.geojson`     | [opendata.paris.fr](https://opendata.paris.fr/explore/dataset/arrondissements/export/) – Official admin boundaries |
| `income_paris_2018.csv`       | [INSEE – FiLoSoFi dataset](https://www.insee.fr/en/statistiques/6443358) – Median disposable income & poverty in 2018 |

---

## 🧰 Tools & Technologies

- **Python**: Pandas, GeoPandas, Matplotlib, Seaborn, SciPy, statsmodels, scikit-learn
- **Mapping**: Folium, QGIS
- **Environment**: Google Colab, GitHub

---

## 🙋 About the Author

**Laura Monteiro**  
Brazilian financial analyst transitioning into data science and climate impact research.  
Passionate about sustainability, inequality, and AI for public good.

- 📍 Based in Paris (for this project)
- 🌱 Focused on urban climate resilience
- 🌎 LinkedIn: [linkedin.com/in/laurammonteiro](https://linkedin.com/in/laurammonteiro)

