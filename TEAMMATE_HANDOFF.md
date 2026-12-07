# SIR Simulator Results Handoff for Nicolas Soltys

**From:** Jaden Bongco's SIR simulation work
**Status:** Simulator figure and underlying daily counts are ready for the report.

The figure shows three reproducible 21-day outbreaks at 70% reporting. It illustrates how random infections and incomplete reporting affect what the estimators observe. Alan's separate confirmation figures cover estimator performance.

## Figures available

- `simulator/sample_trajectories.png` is the three-panel simulator figure.
- `simulator/sample_trajectories.csv` contains the 63 daily rows behind it, including the expected reports for each panel.

## What to review

- Label the panels β = 0.09, 0.25 and 0.42 per day. Their seeds are 545, 42 and 42 respectively. Each panel uses its own vertical scale.
- The bars show new infections, the dots show reports and the dashed line shows expected reports at the known β.
- In the first panel, the only new infection occurred on day 2 and went unreported. The flat line at zero is the observed result.
- In the middle and right panels, day 21 has 39 and 1,054 reported cases respectively. These are daily counts. The 21-day totals are 269 and 4,413.
- Describe the panels as selected examples. The low-rate seed illustrates early extinction. Use the group’s held-out confirmation results to discuss estimator errors.

## Resources

| Resource | Location |
| --- | --- |
| Report figure | `simulator/sample_trajectories.png` |
| Daily source values | `simulator/sample_trajectories.csv` |
| Figure caption and example totals | `simulator/simulation_section.md` |
| Figure generation | `simulator/check_simulator.py` |

Please use the supplied PNG and its caption in the simulation section. You can regenerate both files by running `python check_simulator.py --figure` in the simulator folder.
