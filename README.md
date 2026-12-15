# UHI Analysis: 150 U.S. cities, 2000–2024

Data and code for the manuscript

> Gautam, S., Rijal, S., Shao, Y., Galappaththi, E., Kochersberger, K. *Regional differences in surface urban heat island trends and diurnal asymmetry across 150 U.S. cities, 2000–2024.* Remote Sensing Applications: Society and Environment (in revision).

All satellite data were extracted with the **UHI Analyzer** application:
Gautam, S., Rijal, S., Shao, Y., Regmi, S., Galappaththi, E., Kochersberger, K. (2026). UHI Analyzer: An open source Google Earth Engine application for reproducible surface urban heat island monitoring. *SoftwareX*, 103299. https://doi.org/10.1016/j.softx.2026.103299

## Contents

| Folder | Contents |
|---|---|
| `data/compiled/city_year_suhi_150_baseline.csv` | Clean city-year table (150 cities × 25 years): daytime and nighttime SUHI and urban/vegetated LST for the baseline configuration, with region, size class, hydroclimate label and coordinates. |
| `data/revision_rse/monthly/` | Monthly downloads per city (June–August, 2000–2024) for the baseline and the alternative configurations used in the robustness checks. |
| `data/revision_rse/static/`, `climate/`, `era5/`, `koppen.csv` | Static layers, PRISM/TerraClimate climate, ERA5-Land and Köppen class per city. |
| `data/outputs/` | City metadata and the city-year table of the original submission (kept for comparison). |
| `data/prism/` | PRISM mean annual precipitation at city points, 2000–2024. |
| `code/analysis/` | Python scripts for every statistic, table and figure in the paper. |
| `revision_checks/` | Earth Engine code only for the checks the UHI Analyzer does not offer (see below). |
| `results/` | Trend tables, Table 1/2 inputs, robustness table, valid-observation counts, covariates. |
| `figures/` | Figures in the manuscript and supplement. |

## Baseline configuration (UHI Analyzer options)

MODIS MOD11A1/MYD11A1 v061, Terra + Aqua combined, mandatory QC 0 or 1, June–August with the hottest month per year (night from the same month), NLCD urban classes 22–24 and vegetated reference 21, 41–43, 52, 71 with nearest-epoch snapping, 2023 Census place with the recommended 5/10/15 km buffer. The Terra-only, Aqua-only, fixed June–August mean, shortened record, MCD12Q1, cropland and barren-reference runs also use application options.

## Checks not available in the application (`revision_checks/`)

1. Stricter quality filter (LST error ≤ 1 K)
2. Reference restricted to ±50 m of the urban median elevation (SRTM)
3. Pure-pixel masks (class share ≥ 50% of the 1 km cell)
4. Stable land-cover masks (same class in NLCD 2001 and 2019)
5. NLCD 2019 used for 2020–2024 in place of the 2021 release
6. Per-pixel counts of valid observations in the selected month

The notebook applies the same compositing and masking rules as the application and also writes the baseline columns, which match the application output. `extract_revision_checks_rerun_3_cities.ipynb` reruns Boise, Indianapolis and Nashville (Census name matching). `night_lst_reproducibility_check.ipynb` documents the nighttime value change described below. Set `EE_PROJECT` to your own Earth Engine project before running.

Monthly column names follow `<mask>__<sensor>_<band>_<stat>`: masks `aoi, urb, ref, urb_r19, ref_r19, urb_stab, ref_stab, ref_elev, urb_pure, ref_pure`; sensors `T`, `A`, `TA`; bands `d_std, d_str, n_std, n_str` (day/night, standard/strict QC), `cnt_*` (valid observations), `ndvi`.

## Reproduce the analysis

```
pip install pandas numpy scipy statsmodels pymannkendall matplotlib
cd results
python ../code/analysis/cov.py
python ../code/analysis/main.py
python ../code/analysis/vp.py
python ../code/analysis/orig.py
python ../code/analysis/orig2.py
python ../code/analysis/orig3.py
python ../code/analysis/step1.py
python ../code/analysis/tables.py
python ../code/analysis/robust.py
python ../code/analysis/phasechk.py
python ../code/analysis/phase.py
python ../code/analysis/mor2.py
python ../code/analysis/absnum.py
python ../code/analysis/figs.py
```

## Note on nighttime values

MODIS nighttime LST retrieved from Earth Engine in December 2026 differed from values extracted with the same code in October 2026 (daytime values were unchanged), consistent with archive changes announced before the end of Terra and Aqua operations. All revised results use the December 2026 extraction stored here.

## Data sources

MODIS LST (NASA LP DAAC), NLCD (USGS MRLC), SRTM, PRISM (Oregon State University), TerraClimate, ERA5-Land (Copernicus/ECMWF), Census TIGER/Line 2023, all accessed through Google Earth Engine.
