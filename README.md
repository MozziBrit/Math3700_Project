# Math3700_Project

Spatiotemporal analysis of dockless shared-bicycle demand during the morning peak in Xiamen, China.

Raw trip records are aggregated into a **grid × hour demand matrix** (500 m grid cells, 06:00–10:00).
Sparse PCA extracts interpretable demand modes from that matrix and is compared against a dense PCA
baseline; the low-dimensional components are then used to classify high-demand grid cells and to
produce a dispatch priority map for morning-peak rebalancing.

## Data

**Source:** *Shared bicycle data* — Zenodo record
[10.5281/zenodo.17415891](https://doi.org/10.5281/zenodo.17415891), licensed
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

The dataset covers 21–25 December 2020 (Monday–Friday), 06:00–10:00 UTC+8, over the urban area of
Xiamen, Fujian Province, China: 220 675 validated trip records, 14 071 electronic fences and
2 849 243 GPS trajectory points, in WGS-84.

**Terms of use** (as stated by the data provider):

- Academic research and educational use only; commercial use is prohibited.
- Analysis must stay at an aggregated level — no individual or household identification.
- Any redistribution must keep the same CC BY-NC 4.0 terms.

**The data is not committed to this repository.** `data/` is git-ignored (~115 MB); it is fetched
from Zenodo instead:

```bash
python download_data.py
```

The script downloads the record's zip archive, extracts only the order and electronic-fence CSVs and
moves them into `data/`, expecting:

```
data/order data.csv     # trip records (see note below)
data/STATION.csv        # electronic fence polygons
```

> **Note:** `order data.csv` is delivered as an Excel workbook with a `.csv` extension, so
> `src/data_loader.py` reads it with `pd.read_excel`.

## Repository layout

| Path | Description |
| --- | --- |
| `config.py` | Paths, analysis window (hours 6–9), grid/sample parameters, Xiamen bounding box |
| `download_data.py` | Fetches the dataset from Zenodo into `data/` |
| `src/data_loader.py` | Loads orders and fences, rebuilds timestamps, filters by hour and bounding box |
| `src/spatial_match.py` | Snaps each trip to a 0.005° grid cell (≈500 m) → `matched_orders.parquet` |
| `src/matrix_builder.py` | Builds the grid × hour matrix, filters low-traffic cells, z-scores columns |
| `src/sparse_pca.py` | Scans `alpha` values for Sparse PCA: sparsity vs. explained variance |
| `src/baseline_pca.py` | Dense PCA baseline (4 components) on the same matrix |
| `src/interpret.py` | Names each sparse component after the hours that dominate its loadings |
| `src/visualize.py` | Demand distribution, loadings heatmap, mode maps, ML comparison charts |
| `src/predictive_modle.py` | Random-Forest classifier (top-30 % demand cells) + dispatch priority map |
| `run_pipeline.py` | Placeholder — the stages are currently executed individually |

## Pipeline

Each stage reads the artefacts written by the previous one:

```bash
python download_data.py                  # once, populates data/
python src/spatial_match.py              # -> outputs/matched_orders.parquet
python src/matrix_builder.py             # -> outputs/X_standardized.npz, matrix_raw.csv
python src/sparse_pca.py                 # -> outputs/spca_alpha_*.npz, alpha_scan.csv
python src/baseline_pca.py               # -> outputs/dense_pca.npz, dense_loadings.csv
python src/interpret.py                  # -> outputs/component_names.csv
python src/visualize.py                  # -> outputs/figures/*.png
python src/predictive_modle.py           # -> outputs/figures/dispatch_priority_map.png
```

Scripts must be run from the repository root: they import `config.py` from the parent directory and
resolve paths against the project root.

## Requirements

Python 3.11+ with `pandas`, `numpy`, `geopandas`, `shapely`, `scikit-learn`, `matplotlib`,
`seaborn`, `pyarrow` (parquet), `openpyxl` (Excel input) and `requests`.

## Outputs

`outputs/` holds the generated artefacts (matrices, scan results, figures). Selected figures:

| Figure | What it shows |
| --- | --- |
| `demand_distribution_bar.png` | Distribution of demand across grid cells |
| `loadings_heatmap.png` | Sparse-PCA loadings over the four morning hours |
| `grid_modes_map.png` | Spatial layout of the identified demand modes |
| `alpha_scan_tradeoff.png` | Sparsity / explained-variance trade-off over the `alpha` scan |
| `ml_performance_bar.png` | F1 comparison: raw features vs. dense PCA vs. sparse PCA |
| `ml_confusion_matrix.png` | Confusion matrix of the high-demand classifier |
| `dispatch_priority_map.png` | Grid cells ranked by predicted vehicle-shortage probability |

![Demand modes across the city](outputs/figures/grid_modes_map.png)

![Dispatch priority map](outputs/figures/dispatch_priority_map.png)

## Status

- `run_pipeline.py` is still empty, so the stages above are run by hand.
- `src/visualize.py` and `src/predictive_modle.py` share the model-comparison code; the latter also
  produces the dispatch priority map.
