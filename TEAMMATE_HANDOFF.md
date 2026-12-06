# Neural Network Results Handoff for Nicolas Soltys

**From:** Alan Lu's neural-network and integration work
**Status:** Final figure selection and visual review required

The selected network and classical baseline have complete confirmation outputs for seeds 4346 to 4348. Your next task in this folder is to select readable figures and ensure every caption states the reporting condition, seed or sample size, metric units, and estimator assumptions.

## Figures available

Each `artifacts/alan_candidate_final/seed_<seed>/figures/` directory contains:

- `standard/beta_estimates.png`;
- `standard/absolute_error.png`;
- `standard/training_loss.png`;
- corresponding figures under `reduced_reporting/`.

## What to review

- Use confirmation outputs, not the earlier smoke or baseline figures, for any final claim.
- Make clear that each seed has 750 held-out test outbreaks.
- Label beta and error in units of inverse days.
- Describe the 50% condition as reporting-assumption mismatch without retraining.
- Include the low-case finding: standard network MAE is 0.01805 for at most 20 reports versus 0.01396 for other outbreaks.
- Avoid implying that batch inference timing is single-outbreak application latency.
- Check text size, legends, color distinction, and consistency across standard and reduced-reporting panels.

## Resources

| Resource | Location |
| --- | --- |
| Confirmation summary | `artifacts/alan_candidate_final/summary.json` |
| Per-seed metrics | `artifacts/alan_candidate_final/seed_<seed>/metrics.json` |
| Per-seed predictions | `artifacts/alan_candidate_final/seed_<seed>/predictions.csv` |
| Plot implementation | `visualization/plots.py` |
| Alan's report | `neural_network/BASELINE_REPORT.md` |
| Alan's work log | `neural_network/WORK_LOG.md` |

Please record the chosen figure filenames and draft captions in the documentation component so every plotted claim remains traceable to a saved run.
