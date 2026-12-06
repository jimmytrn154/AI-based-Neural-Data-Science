# A1–A6 "overall analysis" (archive of delivered work)

**Author:** Bohyeon. **Received:** Dec 5, 2026. The files are dated Dec 5; the folder was committed on Dec 6 as an archive.

The code and outputs are stored **as delivered**: nothing was changed or rerun. Only this README was added. The paths in the scripts' docstrings refer to the author's own project layout, not to this repo.

## What A1–A6 cover

All analyses compare PD with control, or look within groups, on microstate coverage or probability in percentage points. Group models are OLS with group + age + sex and HC3 standard errors. Each analysis is its own Benjamini–Hochberg family.

| # | Script | Question | Sample |
|---|---|---|---|
| A1 | `src/01_rest_group_comparison.py` | Rest coverage A–E, PD − control | all valid Rest; matched to Simon |
| A2 | `src/02_simon_group_comparison.py` | Simon coverage A–E, PD − control | Simon QC pass; matched to Rest |
| A3 | `src/03_simon_minus_rest.py` | Simon − Rest change: within each group (sign-flip) and between groups | Rest + Simon paired |
| A4 | `src/04_condition_group_comparison.py` | Congruent and incongruent probability per window (−200–800, N2 200–350, theta 400–750 ms), PD − control | P2.4 fixed sample (136) |
| A5 | `src/05_congruency_group_comparison.py` | Incongruent − congruent ΔP per window and state, PD − control. Freedman–Lane permutation and max-T over 15 tests (seed 20261126) | P2.4 fixed sample (136) |
| A6 | `src/06_congruency_within_group.py` | ΔP ≠ 0 within PD and within control (sign-flip) | P2.4 fixed sample (136) |

`src/oa_common.py` holds the shared helpers. Each script takes `--dataset K5` (default), `K4` (with Central) or `K4noC` (without Central). The outputs are:

- K5: `results/*.csv` and `figures/*.png`
- K4: `results/K4/` and `figures/K4/` (A1–A6)
- K4 without Central: `results/K4_noCentral/` and `figures/K4_noCentral/` (A4–A6 only)
- Slides: `slides/`, 4 decks

The `*_sample_log.csv` files list subject_id and group for each subject, with no age or sex.

## Status (checked Dec 6 by comparing files; nothing rerun)

**K5 results, checked against committed results:**

| Analysis | Compared with | Result |
|---|---|---|
| A2 Simon PD − control, `primary` sample (139: 92 / 47) | `results/features/p4a_generalization.csv`, Simon PD − control | Estimates, CIs and p match **exactly** for A–E. q differs only for D (0.502 vs. 0.558) because the family is different (5 tests here, 10 in p4a) |
| A5, theta window | `P2_4_bohyeon/results/p2_4_permutation_tests.csv` | ΔC and ΔE estimates, SE and HC3 p match **exactly** |
| A5, N2 window | same file | **Close but not exact.** ΔC +2.4635 vs. +2.4629 pp, HC3 p 0.000854 vs. 0.000855; ΔE −0.4350 vs. −0.4347. A5's input `condition_metrics.csv` is not in the repo, so the cause can't be checked |
| A5 permutation p | same file | Not comparable: different seed (20261126 vs. 42) and family (max-T over 15 tests vs. 6). A5 gives N2 ΔC p_FWER 0.014; P2.4 gives 0.004 |
| A1, A3, A4, A6 | — | No committed result uses the same model and sample, so these were **not checked** |

**Other status points:**

- **Not runnable from this repo.** The scripts expect `ROOT/src/overall_analysis/` (this module), `ROOT/src/stats.py` and inputs in `ROOT/data/` (`subjects.csv`, `microstates_task.csv`, `condition_metrics.csv`, `p2_4_fixed_subjects.csv`). This layout and these inputs don't exist here.
- **K4 and K4-without-Central results are unverified.** Their inputs, `data/K4/` and `data/K4_noCentral/condition_metrics.csv`, are missing. The K4-without-Central templates did not come from our pipeline.
- **The K4-without-Central N2 result is superseded.** A5 K4noC gives N2 ΔC PD − control +1.08 pp, p 0.16. It is replaced by the pipeline ablation: the official K5 templates with E removed, back-fitted with the K5 pipeline (`scripts/ablation_noE.py`, `results/ablation_noE/`, commit `13e882a`). That ablation gives N2 ΔC +2.43 pp, p_FWER 0.0024.
- **"Analysis 7" has no script.** `oa_common.py` says "Analyses 1-7", and `06_congruency_within_group.py` refers to log-ratios "in Analysis 7", but no script for Analysis 7 was delivered.
