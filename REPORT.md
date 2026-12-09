# Who Lives in Paris's Heat Islands?
### Surface temperature, green space and income across 870 neighbourhoods

**Laura Monteiro** · December 2026 · [Code and data](https://github.com/laurammonteiro/paris-urban-heat-green-inequality)

---

## Abstract

Urban heat is often assumed to fall hardest on low-income neighbourhoods. I test this for Paris at the scale of 870 inhabited IRIS (INSEE statistical areas of ~2,000 residents). I combine INSEE income data with land surface temperature from 20 cloud-free Landsat 8/9 summer scenes (2015–2025) and Ville de Paris open data on green space and cooling zones. **Neighbourhood heat in Paris is not associated with income** (Spearman ρ = 0.02, 95% CI −0.05 to 0.09). **It is strongly associated with nearby green space** (ρ = −0.46, 95% CI −0.51 to −0.40). Controlling for income and distance to the centre, each additional 10 percentage points of green space within 300 m is associated with surfaces about 0.7 °C cooler. The effect remains after accounting for spatial dependence in a spatial error model. The hottest neighbourhoods form a dense, mineral core (2e, 3e, 9e, 10e, 11e) that is mostly middle- and high-income. Heat and income vary largely independently, but 46 IRIS combine top-quartile heat with bottom-quartile income. They are concentrated along the city's northern, eastern and southern edges (18e, 20e, 10e, 11e, 13e), and they are natural priorities for greening.

---

## 1. Question

Heatwaves are becoming more frequent in Paris. In the 2003 heatwave, excess deaths were concentrated among elderly people living alone in poorly ventilated, top-floor housing. Urban planning can reduce exposure through trees, parks and cooler surfaces. To target that investment, a city needs to know **where heat is concentrated and who lives there**.

This project asks:
1. Are lower-income neighbourhoods in Paris hotter?
2. How strongly does nearby green space relate to neighbourhood heat, once location and income are accounted for?
3. Where do heat and low income coincide?

## 2. Data

| Data | Source | Use |
|---|---|---|
| Median disposable income and poverty rate per IRIS, 2018 | INSEE, FiLoSoFi | Socio-economic status |
| IRIS boundaries | IGN / INSEE | Unit of analysis (870 inhabited IRIS) |
| Green spaces (2,441 polygons) | opendata.paris.fr, *espaces verts* | % green land within 300 m |
| Cooling zones (*îlots de fraîcheur*, 986 polygons) | opendata.paris.fr | % cooling-zone land within 300 m |
| Land surface temperature | USGS Landsat 8/9 Collection 2 Level-2, via Microsoft Planetary Computer | Heat exposure |

**Heat measure.** I searched all June–August Landsat scenes over Paris from 2015 to 2025. I masked cloud, cloud shadow and water pixels with the QA band, and kept the **20 scenes** in which at least 90% of the inhabited area was clear. City-wide mean surface temperature on those days ranged from 29.8 °C to 44.3 °C. For each scene, I averaged pixels within each IRIS and subtracted the city mean for that day. The average of these daily differences (`lst_anom_c`) measures how much hotter or cooler a neighbourhood is than the rest of Paris, independent of the weather on any given day. Neighbourhoods range from −4.1 °C to +3.5 °C relative to the city average (SD 1.1 °C).

The pattern is structural rather than incidental. The rank correlation of IRIS temperatures between any two scenes has a median of **0.88** (range 0.58–0.96), so the same neighbourhoods are hot summer after summer.

**Green-space access.** For each IRIS, I measured the share of land within 300 m (about a 5-minute walk, the WHO access guideline) that is public green space or an official cooling zone.

![Income, green space and heat across Paris](figures/03_three_maps.png)

## 3. Methods

The analysis applies methods from the MITx MicroMasters program in Statistics and Data Science (Probability; Fundamentals of Statistics; Machine Learning with Python):

- **Inference without distributional assumptions:** Spearman correlations with percentile-bootstrap 95% confidence intervals (2,000 resamples) and permutation p-values (5,000 permutations).
- **Regression:** OLS of relative heat on log income, green space within 300 m and distance to the centre. Standard errors are heteroskedasticity-robust (HC3) and cluster-robust by arrondissement.
- **Spatial dependence:** Moran's I with 8-nearest-neighbour weights and permutation inference. Because the residuals were spatially autocorrelated, I also fitted a **spatial error model** by maximum likelihood (PySAL `spreg`).
- **Structure and typology:** principal component analysis, and k-means clustering with k chosen by silhouette score.
- **Uncertainty in rankings:** within-arrondissement bootstrap of mean heat, re-ranked 2,000 times.

All randomness uses a fixed seed. Every number in this report is produced by the notebooks in `/notebook`.

## 4. Results

### 4.1 Heat is not associated with income

| Relationship (n = 870 IRIS) | Spearman ρ | 95% bootstrap CI | Permutation p |
|---|---|---|---|
| Median income vs heat | 0.02 | −0.05 to 0.09 | 0.54 |
| Poverty rate vs heat (n = 631) | −0.02 | −0.10 to 0.06 | 0.67 |
| Green space within 300 m vs heat | **−0.46** | −0.51 to −0.40 | < 0.001 |
| Cooling zones within 300 m vs heat | **−0.44** | −0.49 to −0.38 | < 0.001 |
| Distance to centre vs heat | **−0.45** | −0.51 to −0.40 | < 0.001 |
| Median income vs green space | −0.23 | −0.29 to −0.17 | < 0.001 |

The original hypothesis is not supported. Lower-income IRIS are not hotter on average. If anything, they have slightly *more* green space nearby, because several large parks (Buttes-Chaumont, Père-Lachaise, Parc de la Villette) border lower-income districts in the north-east. Meanwhile the wealthy, dense centre and west-centre (2e, 8e, 9e) have very little green.

### 4.2 Green space is strongly associated with cooler neighbourhoods

![Dose-response](figures/04_dose_response_green.png)

Neighbourhoods in the least-green fifth (median 1.3% green within 300 m) average **+0.60 °C** above the city mean (95% CI 0.46 to 0.75). The greenest fifth (median 13%) average **−0.73 °C** (95% CI −0.90 to −0.56): a gap of about **1.3 °C**. The relationship is monotonic across all five groups.

| Model (outcome: relative heat, °C) | Green space (per pp) | Distance to centre (per km) | Log income | Fit |
|---|---|---|---|---|
| OLS, cluster-robust SEs | **−0.072** (−0.086 to −0.059) | **−0.27** (−0.41 to −0.13) | −0.34 (p = 0.32) | R² = 0.30 |
| Spatial error model (ML) | **−0.051** (z = −7.8) | **−0.22** (z = −3.4) | −0.46 (p = 0.002) | λ = 0.72 |

In OLS, 10 more percentage points of nearby green space corresponds to **0.72 °C cooler** surfaces. Moran's I shows that heat (I = 0.52), green space (0.44), income (0.73) and the OLS residuals (0.36) are all strongly spatially clustered (permutation p = 0.001). In the spatial error model, which allows errors to be correlated between neighbours, the green-space effect shrinks to about **0.5 °C per 10 pp** but stays clearly significant. Income becomes statistically significant in this model, but the effect is negligible in size: 10% higher income corresponds to about 0.05 °C cooler.

### 4.3 Heat and income are independent dimensions

PCA confirms the picture. The first component (49% of variance) is a **green–heat axis**, with green space (+0.71) and heat (−0.69) loading in opposite directions and income barely at all (−0.17). The second component (34%) is almost entirely **income** (0.96).

K-means (k = 3, silhouette 0.32) distinguishes three neighbourhood types:

| Type | IRIS | Median income | Green within 300 m | Relative heat |
|---|---|---|---|---|
| Dense, mineral core | 483 | €34,000 | 2.8% | **+0.39 °C** |
| Lower-income, moderate green | 253 | €21,300 | 5.5% | −0.15 °C |
| Park-adjacent | 134 | €30,700 | 14.4% | **−1.04 °C** |

![Neighbourhood types](figures/05_kmeans_types.png)

The hottest arrondissements are the **9e (+1.31 °C), 3e (+1.23 °C) and 2e (+1.13 °C)**, and the bootstrap places them in the top three in 90% of resamples. The coolest are the **16e (−1.15 °C)** and **19e (−0.97 °C)**. Ranks in the middle of the distribution overlap and should not be over-interpreted.

### 4.4 Where heat and low income coincide

Because heat and income are independent, city-wide averages hide the places where both burdens meet. **46 IRIS** fall in both the hottest quarter and the lowest-income quarter. That's no more than chance would predict (54 expected under independence; binomial p = 0.26), but they are geographically concentrated:
- in the **18e (11 IRIS)** and **20e (7)**, mostly along the northern and eastern edges of the city near the ring road and rail corridors;
- in the **10e, 11e and 13e (6 each)**.

Residents there combine high exposure with low capacity to adapt: less access to air conditioning, holidays away from the city or well-insulated housing. These IRIS are the natural first targets for tree planting and schoolyard greening.

![Priority areas](figures/05_double_burden_map.png)

## 5. Discussion

The data do not support the common assumption that heat in Paris follows income. Heat follows **urban form**: the dense Haussmannian and pre-Haussmannian core, with continuous mineral surfaces and few trees, is consistently hottest regardless of who lives there. Green space is the variable most strongly linked to cooler neighbourhoods. The size of the association (about 0.5–0.7 °C per 10 percentage points of nearby green) gives planners a concrete order of magnitude for what greening could achieve.

For policy, this suggests two complementary strategies:
1. **Cool the core:** street trees, permeable surfaces and courtyard greening in the 2e, 3e, 9e, 10e and 11e, where open space for new parks is scarce.
2. **Target the double-burden edge:** prioritise greening in the 46 hot, low-income IRIS, where exposure meets vulnerability.

## 6. Limitations

- **Surface temperature is not air temperature.** Landsat measures roof and ground temperature around midday (overpass ≈ 10:40 UTC, about 12:40 Paris summer time), not the air temperature residents feel or night-time heat, which matters most for health. The two are correlated, but not identical.
- **Association, not causation.** Green space may correlate with other cooling factors, such as building height, street orientation or proximity to the Seine. The regressions control for location, not for building morphology.
- **Vulnerability is measured by income only.** Age (residents 65+), people living alone, top-floor housing and building insulation are key heat-health risk factors. They are not yet included.
- **Timing.** Income data are from 2018, while the heat data span 2015–2025 and the green-space data are current extracts.
- **IRIS-level averages** hide variation within neighbourhoods.

## 7. Next steps

- Add INSEE census data on age structure and households, and building-level data (BDNB) on age, height and insulation.
- Use night-time temperature or air-temperature sensor networks to measure health-relevant heat.
- **Intervention analysis:** use the opening year of new parks recorded in the green-space dataset, with yearly Landsat temperatures, to test whether areas near newly opened parks cooled relative to similar areas (a difference-in-differences / interrupted time-series design).

## Reproducibility

```
notebook/01_data_preparation.ipynb         build the IRIS dataset
notebook/02_land_surface_temperature.ipynb satellite heat per IRIS (needs internet)
notebook/03_exploration_maps.ipynb         maps and arrondissement summary
notebook/04_statistical_inference.ipynb    correlations, regression, spatial models
notebook/05_machine_learning.ipynb         PCA, clustering, priority areas, rankings
scripts/paris_heat.py, scripts/lst_landsat.py   shared functions
```
Each notebook opens and runs in Google Colab. Processed data and every results table are in `data/processed/`, and figures are in `figures/`.
