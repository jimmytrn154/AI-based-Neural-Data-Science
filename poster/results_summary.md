# Results summary for the poster

Every number the poster may use. All values were **read from committed files on `main`** (no reruns), except the **K validation** section (added Dec 5 at the professor's request; computed from the saved per-subject template maps, commits `245f2d2`, `e154ef4`) and the **Ablation without E** section (added Dec 6 at the professor's request; new back-fit with the A–D templates, `scripts/ablation_noE.py`), and the **Exploratory** section (added Dec 6 after the main results; spectral baseline and LaBraM probe, `scripts/exploratory_spectral.py`, `scripts/exploratory_foundation.py`). Each row gives the claim, the value, the source file, and the commit that produced it ("last" = the commit that last changed the file, when that was a rename or re-save).

Units: coverage in **percentage points (pp)** unless stated. CI = 95% CI. q = Benjamini–Hochberg. Checked on 2026-12-05 against `main` at `ce76159`.

Values the user asked to verify are marked ✅ (match). The issues found on Dec 5 are listed under **Discrepancies** at the end with the decision taken (D1–D11, D13, D14 resolved; D12 open).

`scripts/poster_figures.py` checks that every number drawn or annotated in `poster/figures/print/` appears in this file, and fails otherwise.

---

## 0. Subject flow

Source: `results/tables/subject_flow.csv` (commit `3a1991a`, last `b5d1d46`); membership per subject in `results/tables/samples.csv` (`3a1991a`).

Main path (Rest + Simon): **149 → 147 → 141 → 139 → 136 → 135**

| Step | N | PD / Control | Removed | Used for |
|---|---|---|---|---|
| Rest recorded | 149 | 100 / 49 | | |
| Simon recorded | 147 | 99 / 48 | 2 (sub-C023, sub-P096) | |
| Simon trial-status exclusion (`trials_simon == exclude`) | 141 | 94 / 47 | 6 (`trials_simon == exclude`) | |
| Recording QC (K = 5 template GEV, robust z < −3) | 139 | 92 / 47 | 2 (sub-P001 Rest, sub-P048 Simon) | Rest vs. Simon coverage |
| ≥ 40 kept trials per Simon condition | 136 | 89 / 47 | 3 (sub-P008, sub-P025, sub-P036) | conflict analyses (see D13) |
| Complete covariates (sex recorded F/M) | **135** | 88 / 47 | 1 (sub-P069) | prediction (Phase 3, P4b); 57 with MoCA < 26 |

Side branches (task samples after K = 5 recording QC; test N in brackets):

| Task | Task sample | PD / Control | Test N (Task − Rest and PD − control) |
|---|---|---|---|
| Oddball | 143 | 95 / 48 | **142** (94 / 48) |
| Interval Timing | 137 | 92 / 45 | **136** (91 / 45) |

## Finding 1: E across tasks (and B in PD)

Source: `results/features/p4a_generalization.csv` (commit `b5d1d46`, script `scripts/p4a_stats.py`).
Task − Rest: mean change, bootstrap CI, sign-flip p (10,000 flips). PD − control: OLS with age + sex, HC3 CI and p. q = BH over the 10 tests per task (Simon computed with the same code as a reference).

| Claim | Task | Estimate (pp) | CI | p | q | N (PD/C) | Check |
|---|---|---|---|---|---|---|---|
| E coverage higher than at Rest (Task − Rest) | Simon | **+1.80** | [+0.66, +2.87] | 0.0022 | 0.0055 | 139 (92/47) | ✅ |
| | Oddball | **+2.73** | [+1.34, +4.03] | 0.0001 | 0.0005 | 142 (94/48) | ✅ |
| | Timing | **+1.73** | [+0.10, +3.31] | 0.035 | 0.049 | 136 (91/45) | ✅ |
| PD lower E (PD − control) | Simon | **−4.03** | [−6.58, −1.48] | 0.0019 | 0.0055 | 139 (92/47) | ✅ |
| | Oddball | **−6.16** | [−9.12, −3.20] | 0.00004 | 0.0004 | 142 (94/48) | ✅ |
| | Timing | **−3.73** | [−6.85, −0.62] | 0.019 | 0.035 | 136 (91/45) | ✅ |
| PD higher B (PD − control) | Simon | **+3.83** | [+1.38, +6.28] | 0.0022 | 0.0055 | 139 (92/47) | ✅ |
| | Oddball | **+3.10** | [+0.98, +5.21] | 0.0041 | 0.014 | 142 (94/48) | ✅ |
| | Timing | **+2.56** | [+0.08, +5.05] | 0.043 | **0.054** | 136 (91/45) | ✅ (not significant after BH; D4) |

Other results in the same file (may be useful for context):

| Claim | Values (Task − Rest unless stated) |
|---|---|
| C lower than at Rest in all tasks | Simon −3.00 (q 0.029), Oddball −2.98 (q 0.053), Timing −3.54 (q 0.020) |
| B lower than at Rest in Oddball and Timing | Oddball −1.64 (q 0.036), Timing −1.71 (q 0.020); Simon −0.80 (q 0.35) |
| Timing only | D higher than at Rest +2.52 (q 0.005); PD higher A +4.94 (q 0.020); PD lower D −4.37 (q 0.035) |

### Full table, all states (plotted in `fig_E_across_tasks`)

Same file and commit. Estimates and CIs rounded to 2 decimals, q to 3.

| Test | Task | State | Estimate (pp) | 95% CI | q | N |
|---|---|---|---|---|---|---|
| Task − Rest | Simon | A | +2.20 | [+0.75, +3.67] | 0.005 | 139 |
| Task − Rest | Simon | B | −0.80 | [−2.14, +0.55] | 0.347 | 139 |
| Task − Rest | Simon | C | −3.00 | [−5.33, −0.68] | 0.029 | 139 |
| Task − Rest | Simon | D | −0.21 | [−1.40, +0.95] | 0.745 | 139 |
| Task − Rest | Simon | E | +1.80 | [+0.66, +2.87] | 0.005 | 139 |
| Task − Rest | Oddball | A | +0.65 | [−0.80, +2.09] | 0.361 | 142 |
| Task − Rest | Oddball | B | −1.64 | [−2.89, −0.33] | 0.036 | 142 |
| Task − Rest | Oddball | C | −2.98 | [−5.67, −0.31] | 0.053 | 142 |
| Task − Rest | Oddball | D | +1.24 | [−0.10, +2.50] | 0.084 | 142 |
| Task − Rest | Oddball | E | +2.73 | [+1.34, +4.03] | 0.000 | 142 |
| Task − Rest | Timing | A | +1.01 | [−0.45, +2.44] | 0.197 | 136 |
| Task − Rest | Timing | B | −1.71 | [−2.92, −0.56] | 0.019 | 136 |
| Task − Rest | Timing | C | −3.54 | [−5.96, −1.24] | 0.019 | 136 |
| Task − Rest | Timing | D | +2.52 | [+1.03, +3.94] | 0.005 | 136 |
| Task − Rest | Timing | E | +1.73 | [+0.10, +3.31] | 0.049 | 136 |
| PD − control | Simon | A | +3.65 | [+0.12, +7.17] | 0.071 | 139 |
| PD − control | Simon | B | +3.83 | [+1.38, +6.28] | 0.005 | 139 |
| PD − control | Simon | C | −2.60 | [−7.68, +2.48] | 0.394 | 139 |
| PD − control | Simon | D | −0.84 | [−3.31, +1.62] | 0.558 | 139 |
| PD − control | Simon | E | −4.03 | [−6.58, −1.48] | 0.005 | 139 |
| PD − control | Oddball | A | +2.72 | [−0.35, +5.79] | 0.103 | 142 |
| PD − control | Oddball | B | +3.10 | [+0.98, +5.21] | 0.014 | 142 |
| PD − control | Oddball | C | +3.19 | [−1.99, +8.37] | 0.252 | 142 |
| PD − control | Oddball | D | −2.85 | [−5.58, −0.11] | 0.069 | 142 |
| PD − control | Oddball | E | −6.16 | [−9.12, −3.20] | 0.000 | 142 |
| PD − control | Timing | A | +4.94 | [+1.39, +8.49] | 0.019 | 136 |
| PD − control | Timing | B | +2.56 | [+0.08, +5.05] | 0.054 | 136 |
| PD − control | Timing | C | +0.60 | [−5.07, +6.27] | 0.835 | 136 |
| PD − control | Timing | D | −4.37 | [−8.08, −0.67] | 0.035 | 136 |
| PD − control | Timing | E | −3.73 | [−6.85, −0.62] | 0.035 | 136 |

### K = 4 sensitivity (descriptive, no tests)

Source: table in `PROGRESS.md` (Phase 4a, "K4 side by side", commit `0305172`). No committed CSV of this table; I recomputed the means from the committed feature files `results/features/microstates_task_K4.csv`, `microstates_oddball_K4.csv`, `microstates_timing_K4.csv` (commit `0305172`; Simon/Rest K4 from `fc43817`/`36aea78`) and **all 24 values match**. 'Central' is the K = 4 map that stands for E (K4 Central vs. K5 E |r| = 0.986). PD − control = raw group means, no covariates.

| Task | N (pairs / task) | Central: Task − Rest | Central: PD − control | B: PD − control | Check |
|---|---|---|---|---|---|
| Simon | 138 / 140 | +2.29 | −4.19 | +3.50 | ✅ same direction as K5 |
| Oddball | 139 / 141 | +3.45 | −6.64 | +2.12 | ✅ |
| Timing | 136 / 137 | +2.31 | −3.67 | +1.99 | ✅ |

---

## Finding 2: conflict-related C suppression in the N2 window

Source: `P2_4_bohyeon/results/p2_4_permutation_tests.csv` (commit `2f756b2`, script `P2_4_bohyeon/src/P2_4_permutation_tests.py`). N2 window = 200–350 ms after the Simon cue (`config.yaml`, `simon_conditions.windows_ms.n2: [200, 350]`; theta `[400, 750]`). ΔC = P(C | incongruent) − P(C | congruent); ×100 = pp. N = 136 (89 PD / 47 control).

**Reported on the poster only as p_FWER = 0.004** (Freedman–Lane permutation, age + sex adjusted, max-statistic over 6 tests: ΔC, ΔE, ΔE − ΔC × N2, theta; 10,000 permutations).

| Claim | Value | Source / commit |
|---|---|---|
| **PD − control difference in ΔC, N2** (age + sex adjusted) | **+2.46 pp** (SE 0.74), **p_FWER = 0.004** (0.0041) | `p2_4_permutation_tests.csv`, `2f756b2` ✅ |
| Control mean ΔC, N2 (descriptive) | **−1.96 pp**, 95% t-CI [−3.18, −0.74], n = 47 | per-subject values `seonwoo_S1-S6_review/results/features/conflict.csv` (`80bfae8`), P2.4 sample; mean equals the P2.4 file |
| PD mean ΔC, N2 (descriptive) | **+0.44 pp**, 95% t-CI [−0.41, +1.29], n = 89 | same |
| Group × window interaction on ΔC (theta − N2), PD − control | −2.69 pp, p_perm = 0.0007 (sensitivity with age × window, sex × window: 0.0008) | **Not committed.** `P2_4_updated/` reproduces this value exactly (rerun Dec 5), but its sign-flip rows do not reproduce, so it was not integrated (D12). No commit to cite; not on the poster until committed |

### Pooled time course (supporting panel)

Source: `seonwoo_S1-S6_review/results/figures/seonwoo_state_probabilities.csv` (mean and SEM per state and time) and `seonwoo_S1-S6_review/results/stats/seonwoo_conflict_clusters.csv` (paired cluster permutation over all states, times and both signs), commit `80bfae8`; script `seonwoo_S1-S6_review/notebooks/seonwoo_conflict_stats.py`. **Groups pooled, N = 137** (the P2.4 sample + sub-P069).

| Cluster (p_FWER < 0.05) | Time (ms after cue) | Mean incongruent − congruent | p_FWER |
|---|---|---|---|
| C lower on incongruent trials | **348–512** | −1.21 pp | 0.006 |
| E higher on incongruent trials | **464–576** | +1.62 pp | 0.0076 |

No pooled cluster lies inside the N2 window. The N2 effect is a group difference in window means, not a pooled time-resolved effect (D7, D8).

### Robustness of N2 ΔC (poster section 5 table)

Added Dec 8 for the poster's robustness table. All values read from committed files (no reruns). "Holds" = same sign and same side of q (or p_FWER) = 0.05 as the primary result (rule of `config.yaml` → `phase2.blink_sensitivity_reruns.holds_if`). Primary for reference: +2.46 pp, N = 136 (89 / 47).

| Check | PD − control N2 ΔC | q / p | N (PD / control) | Holds | Source (commit) |
|---|---|---|---|---|---|
| Without state E (A–D templates) | +2.43 pp | p_FWER 0.0024 (2 tests) | 136 (89 / 47) | yes | `results/ablation_noE/conflict_noE.csv` (see "Ablation without E") |
| Blink: Simon recordings with no eye component removed excluded (P2.7) | +2.47 pp | q 0.010 | 127 | yes | `results/features/p2_7_blink_sensitivity.csv` (`440c6a6`), row P2-B8 `group_6 \| adjusted_group \| n2 \| - \| delta_C` (q_check 0.010388) |
| Alpha + aperiodic adjusted (P2.8, full model: alpha peak height, aperiodic exponent and offset) | +2.70 pp | q 0.0068 | 111 (72 / 39) | yes | `P2_8_Seonwoo/03_results/tables/p2_8_alpha_control_tests.csv` (`8ee14e7`), row `primary`, `B8_group_6`, `full`, `n2`, `delta_C` (q_bh 0.006819) |

Caveats:
- P2.8 runs on 111 people: Seonwoo's spectral-fit rule (R² ≥ 0.90) removes 25 of the 136. The same 111 without adjustment give +2.48 pp, q 0.0092.
- N2 ΔC is not significant in two of P2.8's six alternative specifications: all-channel average q 0.064, and only Rest recordings with eye components removed q 0.056 (`PROGRESS.md`, P2.8 review note).
- The q values are BH within the six B8 group tests (parametric, HC3). They are not the permutation p_FWER of the primary result.

---

## Finding 3: prediction null + EEGNet positive control

### Phase 3: nested logistic models (MoCA < 26)

Source: `results/features/phase3_model_comparison.csv` (produced in `1155643` and `56156f9`, last `4c3b349`; script `scripts/phase3_models.py`). N = 135, 57 impaired. Repeated stratified 5-fold × 20, same splits for every model. M0 = age, sex, group; M1 = M0 + Simon error rate (incongruent), RT effect; M2 = M1 + Rest E, Rest B; M3 = M2 + Simon − Rest E, N2 ΔC, theta ΔE.

| Model | AUC (repeat-averaged probabilities) | AUC mean over 20 repeats [2.5–97.5%] | AUC repeat 1 | Brier (repeat-avg) |
|---|---|---|---|---|
| M0 | **0.723** | 0.705 [0.658, 0.741] | 0.708 | 0.208 |
| M1 | **0.719** | 0.695 [0.660, 0.740] | 0.676 | 0.216 |
| M2 | **0.707** | 0.676 [0.619, 0.720] | 0.626 | 0.223 |
| M3 | **0.696** | 0.692 [0.647, 0.732] | 0.674 | 0.230 |
| EEG_LogReg (EEG features only) | 0.589 | 0.574 [0.516, 0.616] | 0.520 | 0.238 |

No CI exists for the repeat-averaged AUCs in the committed files. The figure shows the repeat-averaged AUC as the point and the 2.5–97.5% range of the 20 per-repeat AUCs as the interval, labelled as such (D14).

| Claim | ΔAUC | 95% CI (2,000 subject bootstraps) | Check |
|---|---|---|---|
| **Primary: M3 − M2** (task microstates add nothing beyond Rest EEG) | **−0.011** | **[−0.051, +0.028]** | ✅ |
| M1 − M0 (descriptive) | −0.003 | [−0.052, +0.043] | |
| M2 − M1 (descriptive) | −0.012 | [−0.042, +0.012] | |
| Within PD (N 88, 46 impaired), M3 − M2 (descriptive) | −0.031 | [−0.097, +0.037] | |

### P4b: EEGNet vs. logistic, same 135 subjects and folds (repeat 1)

Source: `results/features/p4b_eegnet_vs_logistic.csv` (produced `21ac843`, last `4c3b349`; script `scripts/p4b_compare.py`). EEGNet-8,2 trained from scratch on Simon cue-locked epochs; subject-level 5-fold CV = Phase 3 repeat 1.

| Target | Model | AUC | 95% CI | Brier | N (pos) | Check |
|---|---|---|---|---|---|---|
| MoCA < 26 | EEGNet | **0.524** | [0.428, 0.623] | 0.285 | 135 (57) | ✅ |
| | EEG_LogReg | **0.520** | [0.422, 0.615] | 0.256 | | ✅ |
| | Δ EEGNet − EEG_LogReg | +0.004 | **[−0.130, +0.135]** (crosses 0) | | | ✅ |
| PD vs. control (positive control) | EEGNet | **0.734** | [0.640, 0.818] | 0.224 | 135 (88 PD) | ✅ |
| | EEG_LogReg | **0.697** | [0.606, 0.782] | 0.210 | | ✅ |
| | Δ EEGNet − EEG_LogReg | +0.038 | **[−0.098, +0.171]** (crosses 0) | | | ✅ |
| | EEG_LogReg, 20-repeat averaged | 0.688 | [0.600, 0.775] | 0.210 | | |

---

## E vs. normative templates (P2.1)

Source: `results/features/p2_1_normative_E_summary.csv`, `results/features/p2_1_normative_matrix.csv`, `P2_1/results/EXTERNAL_E_SHARED_REST_SIMON_COMPARISON.csv` (commit `d7d76e2`; script `P2_1/p2_1_normative_match.py`). |r| = absolute spatial correlation on common channels.

| Claim | Value | Check |
|---|---|---|
| **Cited:** our K5 maps vs. Zanesco 2020 K5 (59 common channels) | A 0.969, B 0.972, C 0.974, D 0.937, **E 0.868** | ✅ |
| Our E best match is their E; runner-up | E 0.868 vs. D 0.431 (gap 0.437) | |
| Rest-only / Simon-only E vs. Zanesco 2020 E | 0.815 / 0.905 | |
| (Not cited) Zanesco 2021a K6: meditation paper, see D9 | 0.843 | |
| Internal: Rest-only E vs. Simon-only E; K4 Central vs. K5 E | 0.948; 0.986 (`PROGRESS.md`, recomputed Nov 15 from `results/templates/`) | |

---

## Recording order (limitation; checked Dec 5)

Source: the original OpenNeuro `participants.tsv` files (ds004584 Rest, ds004580 Simon, ds004574 Oddball, ds004579 Timing; public, CC0) and the course files. Details are in `README.md` → Order of recordings. Because of this, the research question says "between rest and task".

| Claim | Value |
|---|---|
| Task order documented? | No (no scans or session files, no acquisition times; course files have no recording date) |
| Original file number, last digit per task | Rest 1, Simon 3, Oddball 4, Timing 5 (fixed for every person) |
| Simon before Oddball, same day (behavior-file timestamps) | 144 of 144 people with both; median 19 min earlier (range 16–114) |
| Rest recording time | Unknown (no timestamp), so the Rest–task order is unverified |

---

## K validation: template separation and subset stability

Added Dec 5 (professor's feedback). These are computed, not just read: both scripts work from the saved per-subject maps (`fitted_data` in `results/templates/templates_K*.fif`, `36aea78`). They do not change any other result.

### K selection (as committed)

Source: `results/templates/k_selection.csv` and `results/templates/summary.json` (committed in `245f2d2`; produced by `notebooks/chuong_final_templates.py`). The metrics come from pycrostates on the group-level fit. They are not the same computation as the silhouette in the next table.

| K | n fit | Silhouette | Calinski–Harabasz | GEV of templates, subjects mean |
|---|---|---|---|---|
| 4 | 138 | 0.642 | 452 | 0.548 |
| 5 | 139 | 0.500 | 291 | 0.568 |
| 6 | 138 | 0.403 | 221 | 0.584 |
| 7 | 139 | 0.366 | 389 | 0.593 |

- The silhouette ranks K = 4 first. `summary.json` records `primary_k` = 4 from this ranking, but K = 5 was chosen for the analyses (team decision).
- Davies–Bouldin is about 10^15 for K = 4, 6 and 7 (1.90 for K = 5), which is degenerate, so it is not cited.

### Template cluster separation (in-sample)

Source: `template_analysis/results/` (`245f2d2`; script `template_analysis/code/template_cluster_separation.py`). Distance is 1 − |r| on the per-subject maps the group clustering was fit on. The analysis is in-sample, and its silhouettes are identical to the Nov 22 outputs.

| | K = 4 | K = 5 | K = 6 | K = 7 |
|---|---|---|---|---|
| Overall silhouette | 0.409 | 0.343 | 0.293 | 0.281 |

| State silhouette, K = 5 | A 0.365 | B 0.310 | C 0.412 | D 0.307 | E 0.213 |
|---|---|---|---|---|---|

- K = 4 state silhouettes: A 0.405, B 0.363, C 0.463, Central 0.283.
- Template–template |r| (`template_K4_vs_K5_template_distance.csv`): K4 Central vs K5 E 0.986, and K4 Central vs K5 D 0.409.
- Nearest K5 state to D is C, at a template distance of 0.204 (`template_K4_K5_nearest_state.csv`).

### Map progression: draft K = 4 (15 subjects) → full-cohort K = 4 → K = 5

Added Dec 8 for the poster (`fig_K_progression`). Computed by `scripts/poster_figures.py` from the saved templates (`results/templates/templates_K4_draft.fif`, `templates_K4.fif`, `templates_K5.fif`, `36aea78`); no refit. |r| = absolute spatial correlation of the group templates, 64 channels (centred and uncentred agree to 4 decimals).

- **Draft fit:** 15 subjects (10 PD / 5 control; `src.microstates.draft_subjects`, sub-P048 replaced by sub-P009), Rest + Simon, K = 4; 60 per-subject maps. Labels A–D were assigned by eye on Oct 22.
- **Full cohort:** K = 4 on 138 subjects (552 maps), K = 5 on 139 subjects (695 maps).

Draft K = 4 (rows) vs K = 5 (columns):

| | A | B | C | D | E |
|---|---|---|---|---|---|
| Draft A | 0.993 | 0.375 | 0.561 | 0.414 | 0.004 |
| Draft B | 0.512 | 0.969 | 0.373 | 0.530 | 0.018 |
| Draft C | 0.548 | 0.520 | 0.986 | 0.700 | 0.474 |
| Draft D | 0.259 | 0.665 | 0.761 | 0.988 | 0.278 |

Full-cohort K = 4 (rows) vs K = 5 (columns):

| | A | B | C | D | E |
|---|---|---|---|---|---|
| K4 A | 0.999 | 0.356 | 0.590 | 0.407 | 0.065 |
| K4 B | 0.405 | 0.996 | 0.493 | 0.610 | 0.081 |
| K4 C | 0.504 | 0.605 | 0.986 | 0.882 | 0.204 |
| K4 Central | 0.045 | 0.044 | 0.195 | 0.409 | 0.986 |

Draft K = 4 (rows) vs full-cohort K = 4 (columns):

| | A | B | C | Central |
|---|---|---|---|---|
| Draft A | 0.995 | 0.393 | 0.506 | 0.043 |
| Draft B | 0.485 | 0.980 | 0.469 | 0.083 |
| Draft C | 0.559 | 0.474 | 0.951 | 0.338 |
| Draft D | 0.297 | 0.685 | 0.857 | 0.422 |

**Reading:**
- The draft has no E: the best draft match for K5 E is C at 0.474.
- The full-cohort K = 4 has no D: K4 C covers both K5 C (0.986) and K5 D (0.882), and draft D's best full-cohort K = 4 match is C (0.857).
- K = 5 contains both: draft D → K5 D 0.988; K4 Central → K5 E 0.986.
- The subject-mean template GEV of the draft (53.7%, `PROGRESS.md`) needs the raw recordings and was not recomputed. It is not drawn.

### Embedding of the per-subject maps (PCA)

Added Dec 8 for the poster (`fig_K_embedding_stacked`: PCA, UMAP and t-SNE; K = 4 above K = 5). Same maps, label matching, polarity alignment, 1 − |r| distance and embedding settings as `template_analysis/code/template_cluster_separation.py` (PCA 2 components; UMAP 15 neighbours, min_dist 0.1; t-SNE perplexity 30; seed 42). The figure draws the map counts; the PC variances below are not drawn. In-sample: these are the maps the group clustering was fit on.

| K | Maps | PC1 / PC2 variance | Maps per state |
|---|---|---|---|
| 4 | 552 | 46.4% / 27.7% | A 137, B 116, C 241, Central 58 |
| 5 | 695 | 49.5% / 20.5% | A 162, B 152, C 200, D 115, E 66 |

Values equal the Nov 22 figures (`template_analysis/figures/template_K{4,5}_embedding.png`).

### Subset stability (15 → all subjects)

Source: `results/k_validation/subset_stability.csv` (one row per fit) and `subset_stability_summary.csv` (commit `e154ef4`; script `scripts/k_validation_subset_stability.py`, 306 fits, 14 s).

**Method:**
- For n = 15, 30, 60, 90 and 120, 10 subsets per n were drawn, stratified by group (2:1 PD:Control, e.g. 10/5 at n = 15) with the config seed, from the 138 subjects common to the K4 and K5 fits. The same subsets were used for every K and data source.
- At n = all there is one fit on the full fit set (K4 138, K5 139). This reproduces the official templates (K5 shared: |r| = 1.000 for all five states).
- Group-level modified k-means uses the official settings (n_init 100, max_iter 300, seed 42), on per-subject maps from three sources: shared Rest+Simon, Rest-only, or Simon-only.
- **K = 4:** the 4th map is the one left after Hungarian matching to K5 A, B and C. It is labelled D-like if its |r| with K5 D is greater than with K5 E; otherwise it is E/Central-like.
- **K = 5:** Hungarian matching to the official K5 A–E.

**K = 4: share of subsets whose 4th map is E/Central-like (%; D-like = 100 − this)**

| Source | n = 15 | 30 | 60 | 90 | 120 | all |
|---|---|---|---|---|---|---|
| Shared Rest+Simon | 60 | 70 | 90 | 100 | 100 | 100 |
| Rest-only | 60 | 30 | 30 | 50 | 20 | 0 |
| Simon-only | 60 | 50 | 70 | 70 | 50 | 0 |

**K = 4: median |r| of the 4th map with K5 D / K5 E, and of the C-matched map with K5 D (does C absorb D?)**

| Source | n = 15 | 30 | 60 | 90 | 120 | all |
|---|---|---|---|---|---|---|
| Shared: 4th vs D / E | 0.586 / 0.777 | 0.557 / 0.900 | 0.539 / 0.946 | 0.414 / 0.982 | 0.365 / 0.990 | 0.409 / 0.986 |
| Shared: C vs D | 0.843 | 0.830 | 0.868 | 0.879 | 0.884 | 0.882 |
| Rest-only: 4th vs D / E | 0.668 / 0.845 | 0.830 / 0.701 | 0.869 / 0.695 | 0.815 / 0.503 | 0.993 / 0.288 | 0.994 / 0.244 |
| Rest-only: C vs D | 0.817 | 0.775 | 0.845 | 0.802 | 0.732 | 0.718 |
| Simon-only: 4th vs D / E | 0.681 / 0.798 | 0.783 / 0.745 | 0.396 / 0.974 | 0.451 / 0.963 | 0.803 / 0.771 | 0.875 / 0.691 |
| Simon-only: C vs D | 0.833 | 0.855 | 0.887 | 0.878 | 0.837 | 0.829 |

The C-matched map's |r| with K5 C has a median of 0.949–0.997 in every cell. K5 C and K5 D are themselves similar: template distance 0.204, i.e. |r| about 0.80.

**K = 5: recovery of D and E (median |r| [IQR]; % of subsets with |r| ≥ 0.9)**

| Source | State | n = 15 | 30 | 60 | 90 | 120 | all |
|---|---|---|---|---|---|---|---|
| Shared | D | 0.971 [0.915, 0.979]; 80% | 0.976 [0.940, 0.988]; 80% | 0.987 [0.968, 0.996]; 90% | 0.996 [0.991, 0.998]; 100% | 0.996 [0.990, 1.000]; 100% | 1.000; 100% |
| Shared | E | 0.943 [0.877, 0.972]; 70% | 0.951 [0.905, 0.977]; 80% | 0.995 [0.986, 0.996]; 100% | 0.993 [0.986, 0.997]; 100% | 0.999 [0.995, 0.999]; 100% | 1.000; 100% |
| Rest-only | D | 0.979 [0.964, 0.990]; 90% | 0.983 [0.933, 0.993]; 80% | 0.995 [0.987, 0.997]; 90% | 0.996 [0.994, 0.998]; 100% | 0.996 [0.996, 0.997]; 100% | 0.996; 100% |
| Rest-only | E | 0.927 [0.841, 0.952]; 70% | 0.894 [0.754, 0.965]; 50% | 0.973 [0.922, 0.981]; 80% | 0.985 [0.973, 0.987]; 90% | 0.982 [0.981, 0.985]; 100% | 0.984; 100% |
| Simon-only | D | 0.975 [0.932, 0.984]; 90% | 0.979 [0.956, 0.987]; 100% | 0.990 [0.983, 0.995]; 100% | 0.993 [0.986, 0.995]; 100% | 0.995 [0.994, 0.997]; 100% | 0.997; 100% |
| Simon-only | E | 0.933 [0.765, 0.959]; 60% | 0.917 [0.855, 0.965]; 60% | 0.976 [0.962, 0.984]; 90% | 0.976 [0.969, 0.980]; 100% | 0.983 [0.981, 0.986]; 100% | 0.983; 100% |

A, B and C at K = 5 (shared) have medians of 0.975, 0.983 and 0.977 at n = 15 and ≥ 0.996 from n = 60. Per-state values for every source are in `subset_stability_summary.csv`.

**Reference maps vs. official K5 D / E (|r|):**
- Draft K4 map D (15 subjects): 0.988 / 0.278.
- Official K4 Central: 0.409 / 0.986.
- Rest-only K4 4th map: 0.994 / 0.244.
- Simon-only K4 4th map: 0.875 / 0.691.
- (The Rest-only and Simon-only 4th maps carry the stored label "Central" only because of label matching.)

**Reading:**
- With 4 states, which map becomes the 4th depends on the sample:
  - At 15 subjects (the draft's size) it was D-like in 4 of 10 subsets, which is how the draft got a D.
  - With shared Rest+Simon maps it is E/Central-like in every subset from n = 90 on.
  - With Rest-only maps it is D-like at full n (Central absent).
  - With Simon-only maps it is mixed, and D-like at full n.
  - When the 4th map is E-like, C covers the D topography (C vs D median |r| 0.830–0.884).
- With 5 states, D and E are both recovered in every subset from n = 90 (shared), but E is the least stable state at small n.

---

## Ablation without E (professor's feedback item 7; Dec 6)

Source: `results/ablation_noE/generalization_noE.csv`, `conflict_noE.csv` (script `scripts/ablation_noE.py`). These are new computations, not read from earlier files. They do not change any K5 result.

**What was done.** We set the rules before running and report the results as they came out.
- **Templates.** The official `templates_K5.fif` with E removed. The A, B, C and D maps are unchanged.
- **Back-fitting.** Same settings as K5: 2–20 Hz, 250 Hz, smoothing factor 10 with half-window 10, minimum segment 5 samples, edges rejected.
- **Recording QC.** Recomputed for the A–D templates. It excludes the same Rest, Simon and Oddball recordings as K5. Interval Timing loses 2 more (sub-C023, sub-P018), so its test N is 134 (90/44) instead of 136.
- **Tests.** Same tests as `p4a_generalization`, with one BH family of 8 tests per task (Simon is its own family here).
- **N2 ΔC.** Same P2.4 Freedman–Lane code, sample (136) and seed (10,000 permutations). The max-statistic runs over the **2** C tests (N2 and late window), because ΔE and ΔE − ΔC do not exist without E.

**Checks.**
- Run through the same code, the K5 inputs reproduce all 30 rows of `p4a_generalization.csv` exactly.
- K5 conflict values recomputed by the same epoch code match `conflict.csv` (max |diff| 5e-13).
- **Holds** means the same sign and the same side of q (or p_FWER) = 0.05 as K5 (the rule of `config.yaml` → `phase2.blink_sensitivity_reruns.holds_if`).

| Result | Task | K5 (official) estimate [CI], p / q | A–D only estimate [CI], p / q | Holds without E? |
|---|---|---|---|---|
| E higher than at Rest (Task − Rest) | Simon | +1.80 [+0.66, +2.87], p 0.0022 / q 0.0055 | — (no E) | not testable |
| | Oddball | +2.73 [+1.34, +4.03], p 0.0001 / q 0.0005 | — | not testable |
| | Timing | +1.73 [+0.10, +3.31], p 0.035 / q 0.049 | — | not testable |
| PD lower E (PD − control) | Simon | −4.03 [−6.58, −1.48], p 0.0019 / q 0.0055 | — | not testable |
| | Oddball | −6.16 [−9.12, −3.20], p 0.00004 / q 0.0004 | — | not testable |
| | Timing | −3.73 [−6.85, −0.62], p 0.019 / q 0.035 | — | not testable |
| PD higher B (PD − control) | Simon | +3.83 [+1.38, +6.28], p 0.0022 / q 0.0055 | +3.51 [+1.07, +5.95], p 0.0048 / q 0.019 | **yes** |
| | Oddball | +3.10 [+0.98, +5.21], p 0.0041 / q 0.014 | +2.45 [+0.32, +4.59], p 0.024 / q 0.064 | **no** (same sign, q > 0.05) |
| | Timing | +2.56 [+0.08, +5.05], p 0.043 / q 0.054 | +2.15 [−0.41, +4.71], p 0.10 / q 0.11 | not significant in either (same sign) |
| C lower than at Rest (Task − Rest) | Simon | −3.00 [−5.33, −0.68], p 0.014 / q 0.029 | −2.59 [−4.98, −0.16], p 0.038 / q 0.10 | **no** (same sign, q > 0.05) |
| | Oddball | −2.98 [−5.67, −0.31], p 0.026 / q 0.053 | −2.48 [−5.18, +0.22], p 0.061 / q 0.12 | not significant in either (same sign) |
| | Timing | −3.54 [−5.96, −1.24], p 0.0055 / q 0.019 | −3.52 [−6.05, −1.12], p 0.0040 / q 0.014 | **yes** |
| N2 ΔC, PD − control (age + sex) | Simon epochs | +2.46 pp [+1.02, +3.91], p_perm 0.0006, p_FWER 0.004 (6 tests); 0.0016 over the same 2 tests | +2.43 pp [+0.95, +3.90], p_perm 0.0013, p_FWER 0.0024 (2 tests) | **yes** |

Ns: Simon 139 (92/47), Oddball 142 (94/48), Timing K5 136 (91/45) vs. A–D 134 (90/44); N2 ΔC 136 (89/47). CIs: bootstrap for Task − Rest, HC3 for PD − control. The N2 CIs are HC3 Wald intervals for description only; the test is the permutation p.

**Where the E samples went.** These are mean shares of the samples K5 labelled E, over recordings or subjects (descriptive, no tests). In the continuous data E is 12% (Rest) to 14% (Oddball) of samples.

| Data | → A | → B | → C | → D |
|---|---|---|---|---|
| Rest (148 recordings) | 17.5% | 18.1% | 33.8% | 30.4% |
| Simon (140) | 18.3% | 18.3% | 31.0% | 32.4% |
| Simon − Rest (139 paired, bootstrap CI) | +0.7 [−0.3, +1.7] | −0.0 [−1.4, +1.3] | **−2.3 [−3.9, −0.6]** | **+1.7 [+0.4, +3.0]** |
| Oddball (143) / Timing (135) | 17.1 / 17.4% | 17.6 / 17.5% | 31.7 / 30.8% | 33.6 / 34.2% |
| Simon cue epochs, −200 to 800 ms (136) | 18.5% | 18.1% | 31.2% | 32.1% |

Less than 0.1% of E samples became unlabelled. Because of smoothing and the minimum segment length, removing E also relabels 7–11% of the samples K5 had labelled A–D. In total about 18% (Rest) to 21% (Oddball) of samples change label.

**Reading:**
- Finding 2 (N2 ΔC) does not depend on E. Most of the old E samples go to C (about 31–34%), yet the effect hardly changes (+2.43 vs. +2.46 pp) and survives correction.
- Without an E map, the group difference shows up mainly in **D**:
  - PD − control D: Oddball −5.98 [−9.64, −2.31], q 0.0056; Timing −6.41 [−10.91, −1.91], q 0.014; Simon −2.64, q 0.15.
  - Task − Rest D: Oddball +2.76 (q 0.0048), Timing +3.51 (q 0.0008).
  - D is where the largest share of E samples goes.
- B in PD holds for Simon but not for Oddball.
- C Task − Rest holds for Timing but not for Simon.

---

## Exploratory (added Dec 6, after the main results; reported as it came out)

Sources: `results/exploratory/spectral_baseline.csv` (`scripts/exploratory_spectral.py`) and `results/exploratory/foundation_probe.csv` (`scripts/exploratory_foundation.py`). New computations, not read from earlier files; no existing result changed. Same 135 Phase 3 subjects, folds and pipeline as `scripts/phase3_models.py` (StandardScaler + L2 logistic, C by inner 3-fold CV on AUC). All models are EEG-only except M0. Refitted here, EEG_LogReg and M0 reproduce the committed Phase 3 / P4b values exactly (MoCA repeat 1: 0.520 and 0.708; PD repeat 1: 0.697). EEGNet = its committed repeat-1 out-of-fold probabilities. CIs: 2,000 subject bootstraps, with the same resamples for every model of a target and sample.

**What was run.**
- **Spectral baseline.** Built from the committed P2.8 table (`p2_8_rest_spectral.csv`, posterior median). Columns used: `rest_alpha_peak_cf_hz` (alpha peak frequency), `rest_alpha_peak_height_log10` (alpha power above the aperiodic fit), `rest_aperiodic_exponent`, `rest_aperiodic_offset_log10`. The table has no relative theta/alpha/beta power, so none was used.
  - P2.8 QC (`rest_analysis_qc_pass`) passes **110 of 135** (MoCA 46/64; PD 71/39). The model runs on these 110, with EEG_LogReg, M0 and EEGNet re-evaluated on the same 110.
  - 14 of the 110 have no alpha peak. Their alpha peak frequency is imputed with the training-fold median.
- **Foundation probe.** LaBraM-Base (ICLR 2024; official weights `labram-base.pth`, repo commit `c431221`), chosen over CBraMod because it takes channels by name (10-10 vocabulary). CBraMod's weights were pretrained on 19-channel data only.
  - The encoder is frozen; CPU, eval mode, no fine-tuning.
  - Rest recordings: **62 of 64 channels** mapped (I1 and I2 are not in its list); 0.1–75 Hz with a 60 Hz notch; 200 Hz; µV/100.
  - Non-overlapping 4 s windows, never crossing EEGLAB boundaries (median 36 per subject, range 30–85).
  - Mean-pooled 200-d embedding per subject → PCA(20, whitened) inside folds → the same logistic model.
- **M0** = age, sex, group for MoCA; age, sex for PD vs. control (group *is* the label).

| Target | Model | N (pos) | AUC repeat 1 [95% CI] | Brier repeat 1 | AUC 20-repeat avg. prob. [95% CI] | Brier (avg.) |
|---|---|---|---|---|---|---|
| MoCA < 26 | M0 (age, sex, group) | 135 (57) | 0.708 [0.614, 0.793] | 0.211 | 0.723 [0.631, 0.803] | 0.208 |
| | EEG_LogReg | 135 (57) | 0.520 [0.422, 0.615] | 0.256 | 0.589 [0.497, 0.681] | 0.238 |
| | EEGNet | 135 (57) | 0.524 [0.428, 0.623] | 0.285 | — | — |
| | **LaBraM probe** | 135 (57) | **0.586 [0.489, 0.686]** | 0.246 | **0.612 [0.513, 0.709]** | 0.235 |
| | Δ LaBraM − EEG_LogReg | | +0.066 [−0.062, +0.197] | | +0.023 [−0.103, +0.144] | |
| | **Spectral** (P2.8 QC sample) | 110 (46) | **0.289 [0.195, 0.383]** | 0.260 | **0.176 [0.107, 0.264]** | 0.253 |
| | EEG_LogReg, same 110 | 110 (46) | 0.433 [0.326, 0.541] | 0.248 | 0.505 [0.395, 0.614] | 0.245 |
| | M0, same 110 | 110 (46) | 0.703 [0.597, 0.796] | 0.212 | 0.718 [0.618, 0.809] | 0.208 |
| | EEGNet, same 110 | 110 (46) | 0.532 [0.424, 0.646] | 0.279 | — | — |
| | Δ Spectral − EEG_LogReg (110) | | −0.144 [−0.247, −0.041] | | −0.329 [−0.462, −0.194] | |
| PD vs. control | M0 (age, sex) | 135 (88) | 0.618 [0.519, 0.710] | 0.217 | 0.566 [0.464, 0.661] | 0.226 |
| | EEG_LogReg | 135 (88) | 0.697 [0.606, 0.782] | 0.210 | 0.688 [0.600, 0.775] | 0.210 |
| | EEGNet | 135 (88) | 0.734 [0.640, 0.818] | 0.224 | — | — |
| | **LaBraM probe** | 135 (88) | **0.712 [0.613, 0.800]** | 0.212 | **0.749 [0.661, 0.833]** | 0.192 |
| | Δ LaBraM − EEG_LogReg | | +0.015 [−0.105, +0.132] | | +0.061 [−0.050, +0.172] | |
| | **Spectral** (P2.8 QC sample) | 110 (71) | **0.478 [0.371, 0.590]** | 0.241 | **0.525 [0.410, 0.638]** | 0.240 |
| | EEG_LogReg, same 110 | 110 (71) | 0.698 [0.590, 0.799] | 0.202 | 0.685 [0.580, 0.786] | 0.207 |
| | M0, same 110 | 110 (71) | 0.569 [0.454, 0.680] | 0.227 | 0.574 [0.456, 0.683] | 0.224 |
| | EEGNet, same 110 | 110 (71) | 0.764 [0.661, 0.852] | 0.215 | — | — |
| | Δ Spectral − EEG_LogReg (110) | | −0.220 [−0.378, −0.054] | | −0.160 [−0.329, +0.010] | |

Mean AUC over the 20 repeats [2.5–97.5% of repeats]: LaBraM MoCA 0.594 [0.523, 0.679], PD 0.709 [0.634, 0.753]; Spectral MoCA 0.353 [0.299, 0.396], PD 0.510 [0.442, 0.569].

**Below-chance spectral AUC for MoCA.**
- Each spectral feature alone has AUC 0.48–0.49 for MoCA (in-sample, no model), so the features carry no MoCA signal.
- Across the 5 folds of repeat 1, the inner CV picks C anywhere from 0.001 to 100 (checked separately, not in the CSV).
- With labels shuffled (200 permutations, repeat 1), this pipeline gives a null AUC of 0.456 [0.327, 0.587]. The observed 0.289 is below that range (two-sided permutation p = 0.010).
- We read it as no usable signal plus the known downward bias of cross-validated AUC when features are uninformative, **not** as a reversed effect. We did not establish the mechanism.
- For PD vs. control, the observed 0.478 is at chance (null 0.445 [0.302, 0.602], p = 0.73).
- Without alpha peak frequency (3 features, no imputation), MoCA gives 0.263 and PD 0.523 (repeat 1).
- Mechanism (Dec 9, `docs/diagnostics/moca_failure.md`): the 4-feature fit on all 110 reaches only in-sample AUC 0.518; leave-one-out gives 0.000 at C = 0.001 and fresh stratified 5-fold CV 0.33–0.37, so the value is the cross-validation bias of uninformative features. The 135 MoCA folds restricted to the 110 also differ in class balance (impaired fraction 0.29–0.55 per fold), which pushes the pooled and especially the repeat-averaged AUC further down. Imputation was inside the folds (no leakage).

**Reporting rule for spectral results (Dec 9, `config.yaml` → `evaluation_v2.reporting`).**
- Show spectral models **only as pooled out-of-fold AUC on folds re-stratified inside the QC 110** (`results/features/folds_spectral_qc_moca.csv`, `folds_spectral_qc_diagnosis.csv`), next to the mean within-fold AUC (`src/evaluation.py`).
- **Never** show the AUC of the 20-repeat averaged probability for spectral models (0.176 above). It is the most biased summary when features carry no signal.
- The v1 numbers in the tables above came from the restricted 135 folds. Keep them only as the record of what was run; they are superseded for the poster once the v2 rerun exists.

**Reading, one sentence per model.**
- **M0:** beats chance for MoCA (0.708, CI above 0.5) and is still the best MoCA model. For PD (age and sex only) it does not beat chance (0.618 [0.519, 0.710]), and is below EEG_LogReg.
- **EEG_LogReg:** does not beat chance for MoCA (0.520 [0.422, 0.615]) but does for PD (0.697 [0.606, 0.782]), as before.
- **EEGNet:** does not beat chance for MoCA (0.524) but does for PD (0.734 [0.640, 0.818]). Neither is distinguishable from EEG_LogReg (P4b).
- **Spectral baseline:**
  - MoCA: falls *below* chance (0.289 [0.195, 0.383]; see above) and below EEG_LogReg on the same 110 (Δ −0.144 [−0.247, −0.041]).
  - PD: at chance (0.478 [0.371, 0.590]) and below EEG_LogReg (Δ −0.220 [−0.378, −0.054]).
- **LaBraM probe:**
  - MoCA: at chance on repeat 1 (0.586 [0.489, 0.686]). With 20-repeat averaging the CI just clears 0.5 (0.612 [0.513, 0.709]). It does not beat EEG_LogReg (Δ +0.066 [−0.062, +0.197]) and stays well below M0.
  - PD: beats chance (0.712 [0.613, 0.800]; averaged 0.749 [0.661, 0.833]) but is not distinguishable from EEG_LogReg (Δ +0.015 [−0.105, +0.132]) or EEGNet.

**Figure.** `poster/figures/print/fig_model_comparison` (also the bottom of `fig_prediction`, replacing the Dec 5 EEGNet-vs-EEG_LogReg panel). Values drawn:
- Repeat 1 (N = 135) for EEG_LogReg, EEGNet and LaBraM.
- Spectral: the 20-repeat averaged value, n = 110 (MoCA 0.176 [0.107, 0.264]; PD 0.525 [0.410, 0.638]).
- MoCA panel: M0 shaded band. PD panel: age + sex dashed band (M0 is not shown, because it contains group).
- Spectral and LaBraM are drawn hollow (exploratory).

**Bottom line (exploratory).** Neither the resting spectral features nor a frozen pretrained EEG foundation model recovers cognitive status beyond what age, sex and group give. The LaBraM embedding detects diagnosis about as well as EEG_LogReg and EEGNet, so it does carry disease-related information. It still does not separate MoCA, so the MoCA null is unlikely to be only a feature-engineering problem. Exploratory and unregistered: not for the poster's main claims.

---

## Model comparison (matched inputs, v2)

Added Dec 9 (exploratory; branch `model-comparison`). Source: `results/exploratory/model_comparison_matched.csv` (`scripts/model_comparison_matched.py`; summary metrics only, no labels). Inputs: `scripts/mc_inputs.py` (Rest windows for EEGNet, LaBraM Simon embeddings) and `scripts/mc_eegnet.py` (EEGNet v2 out-of-fold probabilities, `results/exploratory/mc_eegnet_{rest,simon}_{oof,log,curves}.csv`). Figure: `poster/figures/print/fig_model_comparison_matched` (`scripts/poster_fig_model_comparison.py`).

**Evaluation (v2, `config.yaml` → `evaluation_v2`; every metric from `src/evaluation.py`).**
- Folds: MoCA `phase3_folds.csv`; PD vs. control `phase3_folds_pd.csv` (stratified on diagnosis); Spectral on the P2.8 QC 110 with `folds_spectral_qc_{moca,diagnosis}.csv`, against the baseline refitted on the same 110 and folds.
- Every model: pooled out-of-fold AUC with a 2,000-resample subject-bootstrap 95% CI, and the mean within-fold AUC. Logistic models: repeat 1 and the 20-repeat mean (pooled AUC per repeat, averaged). EEGNet: repeat 1 only.
- Every Δ: paired subject-level bootstrap (2,000 resamples, seed 42, the same resamples for every model of one target and sample).
- Baselines: MoCA M0 = age, sex, group; PD = age + sex. On the PD-stratified folds age + sex gives 0.562 (repeat 1), not the 0.618 of the MoCA folds used before.
- Spectral: pooled AUC on the re-stratified QC folds only (reporting rule above). Its 20-repeat column is the mean of the per-repeat pooled AUCs, not the AUC of averaged probabilities.

**Matched inputs.**
- All deep models use the same **62 channels** (I1 and I2 dropped: LaBraM has no position for them).
- **Rest.** One set of non-overlapping 4-s windows, identical for both deep models (LaBraM preprocessing: 0.1–75 Hz, 60 Hz notch, 200 Hz; no window crosses an EEGLAB boundary): 5,291 windows, 30–85 per subject. LaBraM uses them at 200 Hz (existing embeddings, re-evaluated on the new PD folds). EEGNet uses the same windows resampled to 128 Hz (512 samples), subject-balanced sampling over windows; subject prediction = mean of window probabilities.
- **Simon.** Correct-trial cue epochs. EEGNet: the v1 cache (−0.2 to 0.8 s, 128 Hz) with I1/I2 dropped by name. LaBraM: same trials, 148–373 per subject. Each −1 to 2.5 s epoch was notch-filtered at 60 Hz, low-passed at 75 Hz and resampled 500 → 200 Hz, then cropped to −0.2 to 0.8 s = **one 200-sample patch per channel** (LaBraM's patch is 1 s at 200 Hz), so every trial is 62 channel tokens × 1 time patch, scaled to µV/100. No 0.1 Hz high-pass: the 3.5-s epoch is too short for it. Embedding = mean over the 62 tokens, then over trials (200-d per subject).
- **EEGNet v2** protocol unchanged (`config.yaml` → `phase4.eegnet_v2`): dropout 0.5, ≤ 32 trials/windows per subject per epoch, validation at step 0 and every 50 steps, best checkpoint, patience 10. Simon: every fold left step 0 (best steps 200–500; best validation loss 0.546–0.681 vs. ~0.70 at step 0). Rest: MoCA best steps 50–1,100; PD folds 3 and 5 kept the untrained network (step 0) and folds 1 and 4 stopped at step 50 with < 0.002 loss gain, so EEGNet barely learned from 4-s rest windows (≈ 3,400 training windows per fold vs. ≈ 27,500 Simon trials).
- Logistic models: StandardScaler + L2 logistic, C from 10⁻³ to 10³ by inner 3-fold CV inside each training fold. LaBraM: PCA(20, whitened) fitted in the training folds. Microstate Rest = `rest_cov_A..E`; Simon = `simon_cov_A..E` + N2 ΔC + theta ΔE; Rest + Simon = EEG_LogReg (Phase 3, pre-specified). Cz delta (Singh 2023): Cz total and evoked delta (1–4 Hz, 0.4–0.75 s, dB) from `scripts/diagnostics/moca_positive_control.py`.

**Analyses.**
- *Direct* (descriptive): EEG model alone minus baseline, same subjects and folds.
- *Incremental* (the fair test): baseline + EEG minus baseline. Logistic models are refitted with the baseline covariates added (LaBraM: PCA on the embedding, concatenated with the scaled covariates).
- † **EEGNet incremental = stacking**: L2 logistic (nested C) on the baseline covariates + EEGNet's out-of-fold logit, in the same repeat-1 folds. It **reuses out-of-fold outputs**: a training subject's logit comes from a network whose training set included the stacker's test fold, so it is mildly optimistic.

Bold = pre-specified (EEG_LogReg Rest + Simon, EEGNet Simon); the rest are exploratory. Italic rows = the non-EEG reference.

**MoCA < 26.**

| Model | Input | N (pos) | AUC repeat 1 [95% CI] | Within-fold | Δ vs. baseline, repeat 1 | Baseline + EEG, repeat 1 | Δ incremental, repeat 1 | AUC 20-rep. mean [95% CI] | Δ incremental, 20-rep. mean |
|---|---|---|---|---|---|---|---|---|---|
| *M0 (age, sex, group)* | non-EEG | 135 (57) | 0.708 [0.614, 0.793] | 0.723 | — | — | — | 0.705 [0.620, 0.782] | — |
| Microstate LogReg | Rest | 135 (57) | 0.484 [0.376, 0.585] | 0.550 | −0.224 [−0.357, −0.099] | 0.689 [0.595, 0.777] | −0.019 [−0.091, +0.054] | 0.535 [0.445, 0.620] | +0.001 [−0.047, +0.046] |
| Microstate LogReg | Simon | 135 (57) | 0.682 [0.589, 0.770] | 0.671 | −0.026 [−0.150, +0.093] | 0.686 [0.593, 0.774] | −0.021 [−0.123, +0.078] | 0.652 [0.570, 0.733] | −0.031 [−0.091, +0.027] |
| **Microstate LogReg** | Rest + Simon | 135 (57) | 0.520 [0.422, 0.615] | 0.532 | −0.188 [−0.308, −0.068] | 0.625 [0.526, 0.718] | −0.083 [−0.173, +0.004] | 0.574 [0.496, 0.653] | −0.045 [−0.098, +0.003] |
| EEGNet † | Rest | 135 (57) | 0.587 [0.490, 0.687] | 0.496 | −0.120 [−0.237, +0.003] | 0.634 [0.529, 0.724] | −0.074 [−0.146, −0.008] | — | — |
| **EEGNet** † | Simon | 135 (57) | 0.597 [0.501, 0.690] | 0.620 | −0.111 [−0.238, +0.017] | 0.695 [0.599, 0.779] | −0.013 [−0.087, +0.059] | — | — |
| LaBraM | Rest | 135 (57) | 0.586 [0.489, 0.686] | 0.602 | −0.122 [−0.238, −0.007] | 0.608 [0.508, 0.704] | −0.100 [−0.212, +0.006] | 0.594 [0.516, 0.671] | −0.058 [−0.120, +0.002] |
| LaBraM | Simon | 135 (57) | 0.570 [0.468, 0.663] | 0.557 | −0.138 [−0.247, −0.034] | 0.629 [0.532, 0.719] | −0.079 [−0.169, +0.002] | 0.581 [0.501, 0.658] | −0.061 [−0.112, −0.013] |
| Cz delta (Singh 2023) | Simon | 135 (57) | 0.630 [0.535, 0.722] | 0.674 | −0.078 [−0.203, +0.042] | 0.710 [0.620, 0.794] | +0.003 [−0.073, +0.075] | 0.634 [0.555, 0.713] | +0.015 [−0.039, +0.070] |
| *M0 (age, sex, group) (QC 110)* | non-EEG | 110 (46) | 0.672 [0.566, 0.771] | 0.720 | — | — | — | 0.683 [0.592, 0.771] | — |
| Spectral | Rest | 110 (46) | 0.365 [0.265, 0.472] | 0.371 | −0.307 [−0.441, −0.174] | 0.646 [0.540, 0.748] | −0.026 [−0.093, +0.035] | 0.353 [0.312, 0.394] | −0.043 [−0.070, −0.019] |

**PD vs. control.**

| Model | Input | N (pos) | AUC repeat 1 [95% CI] | Within-fold | Δ vs. baseline, repeat 1 | Baseline + EEG, repeat 1 | Δ incremental, repeat 1 | AUC 20-rep. mean [95% CI] | Δ incremental, 20-rep. mean |
|---|---|---|---|---|---|---|---|---|---|
| *age + sex* | non-EEG | 135 (88) | 0.562 [0.459, 0.659] | 0.626 | — | — | — | 0.573 [0.494, 0.649] | — |
| Microstate LogReg | Rest | 135 (88) | 0.605 [0.506, 0.702] | 0.626 | +0.043 [−0.100, +0.192] | 0.659 [0.568, 0.747] | +0.097 [−0.011, +0.202] | 0.580 [0.496, 0.665] | +0.047 [−0.037, +0.134] |
| Microstate LogReg | Simon | 135 (88) | 0.741 [0.650, 0.826] | 0.713 | +0.179 [+0.045, +0.316] | 0.748 [0.661, 0.832] | +0.186 [+0.073, +0.308] | 0.689 [0.605, 0.772] | +0.139 [+0.048, +0.234] |
| **Microstate LogReg** | Rest + Simon | 135 (88) | 0.687 [0.596, 0.778] | 0.704 | +0.125 [−0.012, +0.268] | 0.729 [0.633, 0.814] | +0.167 [+0.052, +0.288] | 0.683 [0.604, 0.763] | +0.136 [+0.055, +0.225] |
| EEGNet † | Rest | 135 (88) | 0.578 [0.475, 0.676] | 0.555 | +0.016 [−0.131, +0.160] | 0.585 [0.487, 0.684] | +0.023 [−0.074, +0.117] | — | — |
| **EEGNet** † | Simon | 135 (88) | 0.806 [0.725, 0.874] | 0.823 | +0.244 [+0.119, +0.374] | 0.833 [0.757, 0.897] | +0.271 [+0.169, +0.376] | — | — |
| LaBraM | Rest | 135 (88) | 0.691 [0.598, 0.783] | 0.703 | +0.129 [−0.002, +0.263] | 0.646 [0.547, 0.744] | +0.084 [−0.038, +0.210] | 0.729 [0.653, 0.804] | +0.160 [+0.071, +0.251] |
| LaBraM | Simon | 135 (88) | 0.749 [0.663, 0.827] | 0.777 | +0.187 [+0.065, +0.310] | 0.800 [0.721, 0.874] | +0.238 [+0.144, +0.336] | 0.695 [0.617, 0.767] | +0.172 [+0.081, +0.262] |
| Cz delta (Singh 2023) | Simon | 135 (88) | 0.625 [0.521, 0.731] | 0.625 | +0.063 [−0.073, +0.200] | 0.656 [0.561, 0.755] | +0.094 [−0.003, +0.192] | 0.601 [0.514, 0.691] | +0.089 [+0.006, +0.170] |
| *age + sex (QC 110)* | non-EEG | 110 (71) | 0.605 [0.488, 0.715] | 0.634 | — | — | — | 0.612 [0.509, 0.710] | — |
| Spectral | Rest | 110 (71) | 0.584 [0.467, 0.694] | 0.586 | −0.020 [−0.185, +0.143] | 0.652 [0.542, 0.758] | +0.047 [−0.051, +0.145] | 0.545 [0.450, 0.635] | +0.014 [−0.055, +0.080] |

**Reading.**
- **MoCA < 26: no EEG model adds to M0.** Every incremental Δ (repeat 1) has a CI that includes 0 or lies below it: from −0.100 (LaBraM Rest) to +0.003 (Cz delta). Alone, every EEG model is below M0; the closest is Microstate Simon (0.682 [0.589, 0.770], Δ −0.026), which adds nothing once group is in the model (Δ −0.021 [−0.123, +0.078]), consistent with it carrying disease rather than cognitive information. Cz delta (Singh 2023) alone is 0.630 [0.535, 0.722] and adds +0.003 [−0.073, +0.075] to M0. Matching inputs (62 channels, same windows or trials) did not change the MoCA null.
- **PD vs. control: Simon carries the signal.** Simon inputs beat the age + sex baseline for all three learned model families: EEGNet Simon 0.806 [0.725, 0.874] (incremental † +0.271 [+0.169, +0.376]), LaBraM Simon 0.749 (incremental +0.238 [+0.144, +0.336]), Microstate Simon 0.741 (+0.186 [+0.073, +0.308]). Cz delta (two Simon features) does not (0.625, Δ +0.063 [−0.073, +0.200]). Rest-only inputs are weaker: Microstate Rest 0.605 and EEGNet Rest 0.578 are not distinguishable from the baseline; LaBraM Rest 0.691 is borderline on repeat 1 (Δ +0.129 [−0.002, +0.263]) and clears it on the 20-repeat mean (incremental +0.160 [+0.071, +0.251]). EEG_LogReg (Rest + Simon) adds +0.167 [+0.052, +0.288].
- **Spectral (QC 110):** MoCA 0.365 [0.265, 0.472] on re-stratified folds, still below chance (cross-validation bias of uninformative features; see the reporting rule above), and it adds nothing to M0 (−0.026 [−0.093, +0.035]). PD 0.584 [0.467, 0.694], no different from age + sex (−0.020 [−0.185, +0.143]).
- **Pooled vs. within-fold.** They differ by at most 0.066 in every row except EEGNet Rest for MoCA (pooled 0.587, within-fold 0.496). There the within-fold ranking is at chance, so treat that pooled value as chance too.
- Caveat: EEGNet is a single repeat and its incremental row is stacked (†). Its Simon PD advantage over LaBraM Simon and Microstate Simon has not been tested pairwise here.

**Paired Simon − Rest, PD vs. control (added Dec 9).** Source: `results/exploratory/mc_paired_simon_rest.csv` (`scripts/mc_paired_simon_rest.py`). EEG alone, same 135 (88) subjects and PD folds; paired subject bootstrap (2,000 resamples, seed 42, the same resamples as above). EEGNet uses its saved out-of-fold probabilities (repeat 1). The logistic out-of-fold predictions had not been saved, so they were regenerated with the same code, folds and seed (pooled AUCs identical to the table above) and saved to `results/exploratory/mc_logistic_oof_diagnosis.csv`.

| Model | AUC Simon / Rest, repeat 1 | Δ Simon − Rest, repeat 1 [95% CI] | Within-fold Δ, repeat 1 | AUC Simon / Rest, 20-rep. mean | Δ Simon − Rest, 20-rep. mean [95% CI] |
|---|---|---|---|---|---|
| Microstate LogReg | 0.741 / 0.605 | +0.136 [+0.015, +0.254] | +0.087 | 0.689 / 0.580 | +0.109 [+0.001, +0.215] |
| EEGNet | 0.806 / 0.578 | +0.228 [+0.098, +0.353] | +0.269 | — | — |
| LaBraM | 0.749 / 0.691 | +0.057 [−0.047, +0.164] | +0.074 | 0.695 / 0.729 | −0.033 [−0.114, +0.057] |

- Simon beats Rest for the microstate model (both summaries, the 20-repeat CI only just above 0) and for EEGNet (repeat 1).
- LaBraM shows no difference between inputs; the sign flips between repeat 1 and the 20-repeat mean.
- EEGNet's Rest model barely trained (see above), so part of its gap may reflect the rest training data and not the input type alone.

**Pre-specified head-to-head, v2 (added Dec 9).** Source: `results/exploratory/mc_prespecified_delta.csv` (`scripts/mc_prespecified.py`). EEGNet (Simon, v2, 62 channels; saved out-of-fold probabilities) minus EEG_LogReg (Rest + Simon; repeat-1 predictions regenerated with the same code, folds and seed, AUC identical to the table above), repeat 1, paired subject bootstrap. Replaces the v1 value in `fig_prediction` / P4b (MoCA Δ +0.004 [−0.130, +0.135]).

| Target | N (pos) | EEGNet Simon | EEG_LogReg | Δ EEGNet − EEG_LogReg [95% CI] | Within-fold Δ |
|---|---|---|---|---|---|
| MoCA < 26 | 135 (57) | 0.597 | 0.520 | +0.078 [−0.054, +0.207] | +0.088 |
| PD vs. control | 135 (88) | 0.806 | 0.687 | +0.119 [−0.005, +0.234] | +0.119 |

- The two pre-specified models are not distinguishable for either target; for PD the CI only just includes 0.

---

## Discrepancies (decisions of Dec 5)

No **value** listed in the Dec 5 request differed from the files. The items below were naming, sample, method-wording and figure issues; each now has a decision.

| # | Item | Decision | Status |
|---|---|---|---|
| D1 | Subject-flow wording and missing 136 step | Flow is 149 → 147 (Simon recorded) → 141 (Simon trial-status exclusion) → 139 (recording QC) → 136 (≥ 40 trials/condition; conflict analyses) → 135 (complete covariates; prediction) | ✅ resolved |
| D2 | Oddball / Timing N | Report the test N: **142 / 136** (task samples 143 / 137 in the flow diagram) | ✅ resolved |
| D3 | "EEG_only" | Model name is **EEG_LogReg** everywhere | ✅ resolved |
| D4 | B in Timing (q 0.054) | Wording "same direction in Timing"; not called significant | ✅ resolved |
| D5 | Conflict test method name | Window-mean group test: "Freedman–Lane permutation, max-statistic over 6 tests". Time course: "paired cluster permutation" | ✅ resolved |
| D6 | Several p-values for N2 ΔC | Only **p_FWER = 0.004** is reported. `state_congruency_group_n2.png` (q = 0.013) was removed from the poster candidates and replaced by `fig_conflict_N2_by_group` | ✅ resolved |
| D7 | Pooled time-course figure | Kept as a supporting panel (`fig_conflict_timecourse_pooled`): N2 window marked, caption says groups pooled (N = 137) and that the clusters (C 348–512 ms, E 464–576 ms) lie outside the N2 window. The group effect is shown in `fig_conflict_N2_by_group` | ✅ resolved |
| D8 | "Briefly suppress C 200–350 ms" | novelty.md now reads "show lower C occupancy on conflict trials in the N2 window (200-350 ms)" | ✅ resolved |
| D9 | Zanesco 2021a | Cite **Zanesco 2020** (E \|r\| = 0.868), not 2021a | ✅ resolved |
| D10 | "Holds with K = 4" | novelty.md now reads "Finding 1 also holds descriptively with K = 4" | ✅ resolved |
| D11 | Phase 3 AUC versions | Each panel says which version it shows: repeat-averaged (Phase 3 panel), repeat 1 (model-comparison panels; Spectral is the exception, 20-repeat averaged, labelled; the EEGNet panel was replaced Dec 6) | ✅ resolved |
| D12 | Group × window interaction (`P2_4_updated/`) | **Not integrated.** Rerun on Dec 5 (10,000 permutations, seed 42) reproduces p_FWER 0.0041 and the interaction (p_perm 0.0007 / 0.0008) exactly. But the delivered script now runs a covariate-adjusted sign-flip (section C), and its 18 sign-flip rows do not match the delivered CSV (6 still differ with `--sf-adjust none`). With the default adjustment, Control N2 ΔC q changes from 0.012 to 0.016 and Control theta ΔE − ΔC becomes FDR-significant (q 0.061 → 0.044). Check 5 ("reproducible with seed") prints False in both the committed and the updated script (exact float comparison; pre-existing) | ⏸ open: Bohyeon to confirm which sign-flip version is final and regenerate the CSV |
| D13 | Two different "136" samples | The flow's 136 (139 paired − 3 with < 40 trials) contains sub-P069. The P2.4 conflict sample (also 136, 89 / 47) is the 135 prediction sample + sub-P001 (only sub-P001's Rest failed QC; the conflict analysis uses Simon only) and excludes sub-P069 (sex). Same counts, different membership | ✅ noted in the flow-diagram caption |
| D14 | CI for repeat-averaged Phase 3 AUCs | No committed CI exists. The figure shows the 2.5–97.5% range over the 20 CV repeats, labelled "range over 20 CV repeats", plus the primary ΔAUC M3 − M2 with its bootstrap CI. A true CI would need a new bootstrap (not done: no new analyses) | ✅ resolved (labelled) |
