"""Run the analysis pipeline end to end.

Every stage reads the artefacts written by the previous one, so the order matters:

    spatial_match.matches trips to grid cells   ->  matched_orders.parquet
    matrix_builder.builds the grid x hour matrix ->  X_standardized.npz
    sparse_pca / baseline_pca / interpret        ->  components and their names
    visualize / predictive_model                 ->  figures, dispatch map
    model_comparison / spatial_stats             ->  the two checks the poster reports

Usage
-----
    python run_pipeline.py                  # all analysis stages (data/ must exist)
    python run_pipeline.py --download       # fetch the Zenodo record first
    python run_pipeline.py --only model_comparison spatial_stats
    python run_pipeline.py --list

The first stage needs `data/order data.csv` and `data/STATION.csv`; see README and
download_data.py.
"""
import argparse
import importlib
import logging
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# (name, module, function, what it produces)
STAGES = [
    ("spatial_match", "spatial_match", "match_orders_to_grid", "outputs/matched_orders.parquet"),
    ("matrix", "matrix_builder", "build_matrix", "outputs/X_standardized.npz"),
    ("sparse_pca", "sparse_pca", "scan_and_fit_sparse", "outputs/spca_alpha_*.npz"),
    ("seed_check", "sparse_pca", "check_seed_stability", "outputs/seed_stability.csv"),
    ("dense_pca", "baseline_pca", "run_dense_pca", "outputs/dense_pca.npz"),
    ("interpret", "interpret", "interpret_loadings", "outputs/component_names.csv"),
    ("visualize", "visualize", "run_predictive_model", "outputs/figures/ml_*.png"),
    ("figures", "visualize", "plot_analysis_figures", "outputs/figures/{demand,loadings,modes,alpha}*.png"),
    ("predictive", "predictive_model", "plot_dispatch_priority_map", "outputs/figures/dispatch_priority_map.png"),
    ("importance", "predictive_model", "report_feature_importance", "outputs/feature_importance.csv"),
    ("model_comparison", "model_comparison", "main", "outputs/model_comparison.csv"),
    ("spatial_stats", "spatial_stats", "main", "outputs/spatial_stats.csv"),
]


def run_stage(module_name, function_name):
    module = importlib.import_module(module_name)
    getattr(module, function_name)()


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--download", action="store_true",
                        help="fetch the Zenodo record before running")
    parser.add_argument("--only", nargs="+", metavar="STAGE", help="run only these stages")
    parser.add_argument("--list", action="store_true", help="list the stages and exit")
    args = parser.parse_args()

    if args.list:
        for name, module, func, produces in STAGES:
            print(f"{name:16s} src/{module}.py:{func}  ->  {produces}")
        return

    selected = STAGES
    if args.only:
        wanted = set(args.only)
        unknown = wanted - {s[0] for s in STAGES}
        if unknown:
            parser.error(f"unknown stage(s): {', '.join(sorted(unknown))}")
        selected = [s for s in STAGES if s[0] in wanted]

    if args.download:
        from download_data import download_and_extract_data

        download_and_extract_data()

    for name, module, func, produces in selected:
        logging.info(f"[{name}] {module}.{func}  ->  {produces}")
        started = time.time()
        run_stage(module, func)
        logging.info(f"[{name}] done in {time.time() - started:.1f}s")

    logging.info(f"Finished {len(selected)} stage(s). Artefacts are in outputs/.")


if __name__ == "__main__":
    main()
