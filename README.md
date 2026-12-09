# Visualization: figures and result presentation

**Coordinator: Nicolas Soltys.** Turn the experiment outputs into clear figures
and explanations for the final report. The starter plots already work; your next
job is to review them, improve presentation, and explain what the results show.
All teammates should help check the interpretation.

## What is in this directory

- [plots.py](plots.py): `save_figures(y_true, nn_predictions, baseline_predictions,
  history, output_dir)` writes three PNGs and returns their paths.
- `__init__.py`: exposes the plotting function to the experiment runner.
- `README.md`: your task and handoff guide.
- [make_final_figures.py](make_final_figures.py): draws the report figures from the
  final run into `docs/figures/`. Run from the workspace root:
  `python -m visualization.make_final_figures`. It writes one folder per seed
  (`seed_4346/`, `seed_4347/`, `seed_4348/`, each with `standard/` and
  `reduced_reporting/`), an `average/` folder that combines all three seeds
  (`save_average_figures` in `plots.py`), the simulator example figure, and
  `figure_sources.csv` with the number of outbreaks and MAE behind every figure.
  Each seed has 750 test outbreaks, so the combined MAE equals the average of the
  three seeds' MAEs. The report `docs/FINAL_REPORT.tex` reads these folders.

Matplotlib uses the headless `Agg` backend, so generating figures does not require
a display window. The function closes figures after saving them.

## Your remaining tasks

- [ ] Review the existing parity plot, error histogram, and learning curves for
  readable text, legends, units, and consistent colors for both estimators.
- [ ] Work with the [evaluation team](../evaluation/README.md) to add an
  outbreak-size comparison figure. Show the low-case group definition and sample
  count; the starter threshold is at most 20 total reported cases over 21 days.
- [ ] Prepare comparisons of 70% and 50% reporting and results across the team's
  agreed seeds. Label every reporting condition and explain any error bars.
- [ ] Include uncertainty, difficult outbreaks, and implausible network estimates
  in the discussion. Report a stronger baseline honestly if that is the outcome.
- [ ] Select final figures after settings are frozen. Keep small smoke-run plots
  separate from the figures used as final experimental evidence.
- [ ] Write figure captions and result explanations with units, sample sizes,
  settings, seeds, and limitations. Coordinate the report in [docs/](../docs/README.md).

## Inputs, outputs, and handoffs

Alan's experiment runner supplies true beta values, both estimators' predictions,
and training history. Each prediction array must match the same held-out outbreak
IDs in the same order. `history` contains `train_mse` and `validation_mse`; do not
use test error as a training curve or to choose model settings.

The starter function saves:

| File | What teammates should learn from it |
| --- | --- |
| `beta_estimates.png` | How close each beta estimate is to its true value |
| `absolute_error.png` | The distribution of absolute beta errors for both methods |
| `training_loss.png` | Training and validation MSE over training epochs |

Beta and absolute error use units of per day; beta MSE uses per day squared.
The runner puts these files under each seed's `figures/standard/` and
`figures/reduced_reporting/` directories. The training curve is the same for both
conditions because the model is trained once at 70% reporting. For the 50% test,
both estimators retain their 70% reporting assumption; describe it as sensitivity
to a reporting mismatch, with no retraining at 50%.

Use `predictions.csv`, `metrics.json`, `history.json`, and `run_settings.json` to
check captions and values. Hand the team a reproducible figure set, captions, and
a short explanation of the findings, including whether the 10% MAE improvement
goal was achieved. Keep the source run and seed identifiable for every figure.

## Run and review

Keep the component repositories together as sibling folders. From the **EpiLab
workspace root**, install the shared dependencies using the [setup guide](../README.md),
then run:

```powershell
.\venv\Scripts\python.exe run_experiment.py --num-outbreaks 200 --epochs 20 --output-dir artifacts/smoke
```

Open `artifacts/smoke/seed_3346/figures/standard/` and `figures/reduced_reporting/`
to check that all three PNGs render correctly. Compare plotted patterns with the
saved metrics. Agree on final run settings with the team before preparing report
figures; the [project plan](../docs/PROJECT_PLAN.md) lists the remaining decisions.
