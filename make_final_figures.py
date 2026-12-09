"""Draw the report figures from a saved run into docs/figures.

Uses only numpy and matplotlib (no retraining, no pandas). Run from the EpiLab
workspace root:

    .\\venv\\Scripts\\python.exe -m visualization.make_final_figures

Reads   neural_network/artifacts/alan_candidate_final/seed_*/predictions.csv + history.json
Writes  docs/figures/seed_<seed>/<condition>/{beta_estimates,absolute_error,training_loss}.png
        docs/figures/average/<condition>/{beta_estimates,absolute_error}.png
        docs/figures/average/training_loss.png        (every seed's learning curves)
        docs/figures/sample_trajectories.png          (copied from simulator/)
        docs/figures/figure_sources.csv               (n and MAE behind each figure)

<condition> is standard (70% reporting) or reduced_reporting (50%). The average
figures combine every seed's test outbreaks. Each seed has the same number of
test outbreaks, so the combined MAE equals the average of the seeds' MAEs.
"""
import argparse
import csv
import json
import shutil
from pathlib import Path

import numpy as np

from .plots import save_average_figures, save_figures


def load_condition(rows, condition):
    sub = sorted((r for r in rows if r["condition"] == condition), key=lambda r: int(r["outbreak_id"]))
    return (np.array([float(r["true_beta"]) for r in sub]),
            np.array([float(r["neural_network_beta"]) for r in sub]),
            np.array([float(r["baseline_beta"]) for r in sub]),
            sub[0]["reporting_probability"])


def mae(truth, estimate):
    return float(np.abs(estimate - truth).mean())


def source_row(label, condition, rate, n, nn_mae, bl_mae, folder):
    return {"seed": label, "condition": condition, "reporting_probability": rate, "n_test_outbreaks": n,
            "nn_mae": f"{nn_mae:.5f}", "baseline_mae": f"{bl_mae:.5f}",
            "mae_improvement_percent": f"{100 * (1 - nn_mae / bl_mae):.1f}", "folder": str(folder)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="neural_network/artifacts/alan_candidate_final")
    ap.add_argument("--out", default="docs/figures")
    ap.add_argument("--trajectories", default="simulator/sample_trajectories.png",
                    help="simulator example figure to copy next to the report figures")
    a = ap.parse_args()
    run, out = Path(a.run), Path(a.out)
    seed_dirs = sorted(run.glob("seed_*"))
    if not seed_dirs:
        raise SystemExit(f"No seed_* folders in {run.resolve()} - run this from the EpiLab workspace root.")

    rows_out, per_condition = [], {}
    for seed_dir in seed_dirs:
        seed = seed_dir.name.removeprefix("seed_")
        history = json.loads((seed_dir / "history.json").read_text())
        with open(seed_dir / "predictions.csv", newline="") as f:
            data = list(csv.DictReader(f))
        for condition in dict.fromkeys(r["condition"] for r in data):
            truth, nn, bl, rate = load_condition(data, condition)
            paths = save_figures(truth, nn, bl, history, out / seed_dir.name / condition)
            rows_out.append(source_row(seed, condition, rate, len(truth), mae(truth, nn), mae(truth, bl), paths[0].parent))
            per_condition.setdefault(condition, {})[seed] = {
                "y_true": truth, "nn_predictions": nn, "baseline_predictions": bl, "history": history, "rate": rate}
            print(f"{seed_dir.name} {condition}: n={len(truth)}  NN MAE {mae(truth, nn):.5f}  SIR MAE {mae(truth, bl):.5f}")

    for condition, seeds in per_condition.items():
        sizes = {len(r["y_true"]) for r in seeds.values()}
        if len(sizes) != 1:
            print(f"Note: seeds have different test-set sizes {sorted(sizes)}; the combined MAE then weights larger seeds more.")
        paths = save_average_figures(seeds, out / "average" / condition)
        # One learning-curve figure covers every condition (the model is trained once).
        (out / "average" / "training_loss.png").unlink(missing_ok=True)
        paths[2].rename(out / "average" / "training_loss.png")
        nn_mae = float(np.mean([mae(r["y_true"], r["nn_predictions"]) for r in seeds.values()]))
        bl_mae = float(np.mean([mae(r["y_true"], r["baseline_predictions"]) for r in seeds.values()]))
        n = sum(len(r["y_true"]) for r in seeds.values())
        rate = next(iter(seeds.values()))["rate"]
        rows_out.append(source_row("average", condition, rate, n, nn_mae, bl_mae, paths[0].parent))
        print(f"average {condition}: n={n}  NN MAE {nn_mae:.5f}  SIR MAE {bl_mae:.5f}")

    trajectories = Path(a.trajectories)
    if trajectories.exists():
        shutil.copy2(trajectories, out / trajectories.name)

    with open(out / "figure_sources.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
        w.writeheader()
        w.writerows(rows_out)
    print(f"Figures written to {out.resolve()}")


if __name__ == "__main__":
    main()
