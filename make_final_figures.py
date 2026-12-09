"""Redraw the report figures from a saved run using save_figures() unchanged.

Uses only numpy and matplotlib (no retraining, no pandas). Run from the EpiLab
workspace root:

    .\\venv\\Scripts\\python.exe -m visualization.make_final_figures

Reads   neural_network/artifacts/alan_candidate_final/seed_*/predictions.csv + history.json
Writes  report_figures/seed_<seed>/<condition>/{beta_estimates,absolute_error,training_loss}.png
        report_figures/figure_sources.csv   (MAE / n per figure, to check captions)
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from .plots import save_figures


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="neural_network/artifacts/alan_candidate_final")
    ap.add_argument("--out", default="report_figures")
    a = ap.parse_args()
    run, out = Path(a.run), Path(a.out)
    seeds = sorted(run.glob("seed_*"))
    if not seeds:
        raise SystemExit(f"No seed_* folders in {run.resolve()} - run this from the EpiLab workspace root.")
    rows = []
    for seed_dir in seeds:
        history = json.loads((seed_dir / "history.json").read_text())
        with open(seed_dir / "predictions.csv", newline="") as f:
            data = list(csv.DictReader(f))
        for condition in dict.fromkeys(r["condition"] for r in data):
            sub = [r for r in data if r["condition"] == condition]
            sub.sort(key=lambda r: int(r["outbreak_id"]))
            truth = np.array([float(r["true_beta"]) for r in sub])
            nn = np.array([float(r["neural_network_beta"]) for r in sub])
            bl = np.array([float(r["baseline_beta"]) for r in sub])
            paths = save_figures(truth, nn, bl, history, out / seed_dir.name / condition)
            nn_mae, bl_mae = np.abs(nn - truth).mean(), np.abs(bl - truth).mean()
            rows.append({"seed": seed_dir.name.removeprefix("seed_"), "condition": condition,
                         "reporting_probability": sub[0]["reporting_probability"], "n_test_outbreaks": len(sub),
                         "nn_mae": f"{nn_mae:.5f}", "baseline_mae": f"{bl_mae:.5f}",
                         "mae_improvement_percent": f"{100 * (1 - nn_mae / bl_mae):.1f}",
                         "folder": str(paths[0].parent)})
            print(f"{seed_dir.name} {condition}: n={len(sub)}  NN MAE {nn_mae:.5f}  SIR MAE {bl_mae:.5f}")
    with open(out / "figure_sources.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f"Figures written to {out.resolve()}")


if __name__ == "__main__":
    main()
