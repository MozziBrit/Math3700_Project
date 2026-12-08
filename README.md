# Math3700_Project

Spatiotemporal analysis of dockless shared-bicycle demand during the morning peak in Xiamen, China.

Raw trip records are aggregated into a **grid × hour demand matrix** (500 m grid cells, 06:00–10:00).
Sparse PCA extracts interpretable demand modes from that matrix and is compared against a dense PCA
baseline; the low-dimensional components are then used to classify high-demand grid cells and to
produce a dispatch priority map for morning-peak rebalancing.

The project asks two questions:

1. **Interpretation.** Does an L1 penalty make the four-hour demand profile *readable* — can each
   component be named by an hour — where dense PCA cannot?
2. **Use.** Does that representation survive into the two decisions an operator actually makes:
   flagging high-demand cells, and ranking where to dispatch?

Both are tested on the same 287 cells, with the same 5-fold split and the same label; only the
representation changes.

## Data

**Source:** *Shared bicycle data* — Zenodo record
[10.5281/zenodo.17415891](https://doi.org/10.5281/zenodo.17415891), licensed
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

The dataset is documented in:

> Cai, J., Wen, Q., Chen, T., Xie, L., Yu, J., & Liu, Y. (2026). Comprehensive spatiotemporal dataset
> of shared bicycle operations in Xiamen China. *Scientific Data* 13, 217.
> [doi:10.1038/s41597-025-06534-z](https://doi.org/10.1038/s41597-025-06534-z)

It covers 21–25 December 2020 (Monday–Friday), 06:00–10:00 UTC+8, over the urban area of Xiamen,
Fujian Province, China: 220 675 validated trip records, 14 071 electronic fences and 2 849 243 GPS
trajectory points, in WGS-84.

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
| `run_pipeline.py` | Runs the stages below in order (`--list`, `--only`, `--download`) |
| `src/data_loader.py` | Loads orders and fences, rebuilds timestamps, filters by hour and bounding box |
| `src/spatial_match.py` | Snaps each trip to a 0.005° grid cell (≈500 m) → `matched_orders.parquet` |
| `src/matrix_builder.py` | Builds the grid × hour matrix, filters low-traffic cells, z-scores columns |
| `src/sparse_pca.py` | Scans `alpha` for Sparse PCA: sparsity vs. two-component reconstruction R² |
| `src/baseline_pca.py` | Dense PCA baseline (4 components) on the same matrix |
| `src/interpret.py` | Names each sparse component after the hours that dominate its loadings |
| `src/visualize.py` | Demand distribution, loadings heatmap, mode maps, ML comparison charts |
| `src/predictive_model.py` | Random-Forest classifier (top-30 % demand cells) + dispatch priority map |
| `src/model_comparison.py` | Six learners × three representations, fixed defaults, 5-fold CV |
| `src/spatial_stats.py` | Moran's I on the mode scores + join-count test on the mode labels |
| `poster/` | A1 poster (PDF/PPTX), its figures and the script that builds it |

## Pipeline

```bash
python download_data.py                  # once, populates data/
python run_pipeline.py                   # every stage below, in order
python run_pipeline.py --only model_comparison spatial_stats
python run_pipeline.py --list            # what each stage writes
```

Stages, in order:

```bash
python src/spatial_match.py    # -> outputs/matched_orders.parquet
python src/matrix_builder.py   # -> outputs/X_standardized.npz, matrix_raw.csv
python src/sparse_pca.py       # -> outputs/spca_alpha_*.npz, alpha_scan.csv
python src/baseline_pca.py     # -> outputs/dense_pca.npz, dense_loadings.csv
python src/interpret.py        # -> outputs/component_names.csv
python src/visualize.py        # -> outputs/figures/*.png
python src/predictive_model.py # -> outputs/figures/dispatch_priority_map.png
python src/model_comparison.py # -> outputs/model_comparison.csv
python src/spatial_stats.py    # -> outputs/spatial_stats.csv
```

Scripts must be run from the repository root: they import `config.py` from the parent directory and
resolve paths against the project root.

## Results

### 1. Sparse loadings are readable, dense loadings are not

With `alpha = 0.01`, 7 of the 16 loadings are exactly zero and every remaining component points at a
single hour; the dense solution has 16 non-zero loadings and no component can be named.

`alpha` is chosen on the reconstruction error of the **two-component** embedding
(`R² = 1 − ‖X − Z₂B₂ᵀ‖² / ‖X − X̄‖²`), not on summed variance shares: sparse components are not
orthogonal, so per-component variance shares do not add up and give a non-monotone curve.
At `alpha = 0.01` two components still reconstruct 88 % of the four-hour profile; by `alpha = 0.05`
the value drops to 50 %, because every component has collapsed onto a single hour. Refitting the
chosen model with ten different random seeds gives bit-identical loadings
(`outputs/seed_stability.csv`), so the non-convexity is not a practical problem here.

| Component | Dense loading (6/7/8/9 h) | Sparse loading (6/7/8/9 h) | Named after |
| --- | --- | --- | --- |
| PC1 | 0.46 / 0.53 / 0.52 / 0.49 | 0.37 / 0.62 / 0.52 / 0.45 | level (all hours) |
| PC2 | 0.74 / 0.20 / −0.35 / −0.54 | **1.00** / 0 / 0 / 0 | 06:00 early-bird |
| PC3 | 0.39 / −0.51 / −0.43 / 0.63 | 0 / −0.29 / 0 / **0.96** | 09:00 late-morning |
| PC4 | 0.29 / −0.65 / 0.65 / −0.27 | 0 / −0.38 / **0.93** / 0 | 08:00 commuter |

### 2. Sparsity costs no significant accuracy

Six learners on three representations, fixed defaults, 5-fold CV, target = top 30 % of morning demand
(≥ 172 departures/day, 86 of 287 cells). Cell = mean F1 on the high-demand class.

| Learner | raw 4 hours | dense PCA (4) | sparse PCA (4) |
| --- | --- | --- | --- |
| Linear SVM | **0.976** | 0.944 | 0.944 |
| MLP (16) | 0.967 | 0.954 | **0.977** |
| Random forest | 0.954 | 0.935 | 0.952 |
| Logistic regression | 0.951 | 0.956 | 0.937 |
| Gradient boosting | 0.925 | 0.960 | 0.951 |
| KNN (k = 15) | 0.919 | 0.762 | 0.764 |

Fold-level SD runs 0.013–0.059, so gaps below ~0.03 are not distinguishable. Sparse and dense land
within 0.024 of each other for *every* learner: on accuracy the two are interchangeable, and the
ceiling is set by the raw profile (linear SVM 0.976), which is close to linearly separable on total
volume. **The case for sparsity is legibility, not F1.** The random forest used for the dispatch map
reaches F1 0.952 with 97.2 % accuracy (198 / 3 / 5 / 81) and spends 76 % of its splits on the level
axis (`outputs/feature_importance.csv`: PC1 0.764, PC2 0.043, PC3 0.116, PC4 0.076).

![Model comparison](outputs/figures/model_comparison_heatmap.png)

### 3. Timing varies smoothly, but the mode labels interleave

Moran's I on the continuous scores (row-standardised 8-neighbour weights, 4 999 permutations):

| Variable | Moran's I | p |
| --- | --- | --- |
| Demand (trips/day) | 0.256 | < 0.001 |
| PC1 level | 0.269 | < 0.001 |
| PC2 early-bird | 0.169 | < 0.001 |
| PC3 late-morning | 0.355 | < 0.001 |
| PC4 commuter | 0.280 | < 0.001 |

Yet only 44 % of adjacent cells share a mode label (42 % expected, p = 0.15). Timing varies as a
fine-grained gradient rather than in districts, so rebalancing has to be assigned per cell, not per
neighbourhood.

## Poster

`poster/poster_sparse_pca_xiamen_A1.pdf` is the A1 poster (594 × 841 mm) built from these results;
`poster/build_poster.py` regenerates it from the figures in `outputs/figures/`.

## Requirements

Python 3.11+ with `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `seaborn`, `pyarrow`
(parquet), `openpyxl` (Excel input) and `requests`. `geopandas` + `shapely` are needed only for
`data_loader.load_fences` (fence polygons); the order pipeline, the models and the figures run
without them.

## Outputs

`outputs/` holds the generated artefacts (matrices, scan results, figures). Selected figures:

| Figure | What it shows |
| --- | --- |
| `demand_distribution_bar.png` | Distribution of demand across grid cells |
| `loadings_heatmap.png` | Dense vs. sparse loadings over the four morning hours |
| `grid_modes_map.png` | Spatial layout of the identified demand modes |
| `alpha_scan_tradeoff.png` | Sparsity / fidelity trade-off over the `alpha` scan |
| `ml_performance_bar.png` | F1: raw features vs. dense PCA vs. sparse PCA |
| `ml_confusion_matrix.png` | Confusion matrix of the high-demand classifier |
| `model_comparison_heatmap.png` | F1 for 6 learners × 3 representations (with fold SD) |
| `dispatch_priority_map.png` | Cells ranked by predicted high-demand probability |

![Demand modes across the city](outputs/figures/grid_modes_map.png)

![Dispatch priority map](outputs/figures/dispatch_priority_map.png)
