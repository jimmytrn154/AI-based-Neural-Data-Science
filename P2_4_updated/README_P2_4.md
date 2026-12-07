# P2.4 — Fixed-sample reproduction, permutation and surrogate tests

This step re-tests the B7/B8 microstate conflict effects (K5) on a frozen subject sample, using permutation and surrogate inference.
The conflict effect is ΔX = P(X | Incongruent) − P(X | Congruent) for microstate X.

## Run (from project root)

```bash
python src/P2_4_prepare_fixed_sample.py   # Step 1: freeze sample, reproduce B7/B8
python src/P2_4_permutation_tests.py      # Steps 2–4 + C group × window interaction
python src/P2_4_transition_surrogate.py   # Step 5: C↔E transition surrogate tests
```

Requires pandas, numpy, scipy, matplotlib and statsmodels.

> **Note:** `P2_4_transition_surrogate.py` reads `data/p2_4_fixed_subjects.csv`. Copy that file from `results/P2_4/` after Step 1.

## Inputs

| Script | Required | Optional (verification only) |
|---|---|---|
| prepare_fixed_sample | `data/conflict.csv`, `data/subjects.csv`, `src/B7_*.py`, `src/B8_*.py`, `src/stats.py` | `results/task/B7_conflict_state_contrast.csv`, `results/task/b8_adjusted_tests_task.csv` (re-run in a temp copy if absent) |
| permutation_tests | `results/P2_4/p2_4_fixed_subjects.csv`, `results/P2_4/p2_4_reproduced_results.csv` | `results/P2_4/p2_4_freedman_lane_results.csv` |
| transition_surrogate | `data/p2_3_trial_label_sequences.csv`, `data/p2_4_fixed_subjects.csv` | `data/conflict_transition_probabilities.csv`, `data/p2_3_{transition_details,subject_qc,ce_transitions}.csv` |

## Sample

- N = 136 (PD 89, Control 47).
- B8 criteria: Simon QC ok/partial; group PD or Control; sex F or M; numeric age.
- Excluded: sub-P069 (sex coded "F|M").
- Every test uses the same ordered subject list.

## Methods

| Script | Section | Test | Inference | Multiplicity |
|---|---|---|---|---|
| permutation_tests | A/B | PD − Control on ΔC, ΔE, ΔE−ΔC × {N2, theta} (6 tests) | Freedman–Lane; `Y ~ PD + age + male`; HC3 t | max-T FWER over the 6 tests |
| | C | Conflict effect ≠ 0 in All / PD / Control (18 tests) | Sign-flip with nuisance; `d ~ 1 + centred age + male` (All: + group); `--sf-adjust age_sex\|sex\|none` | BH-FDR within `vs_zero_12` and `all_subjects_6` |
| | D | C group × window interaction: `w = ΔC(theta) − ΔC(N2) ~ PD` (equal to B8 `interaction_3`) | Freedman–Lane; sensitivity model adds age + male | Single test |
| transition_surrogate | — | Excess C→E, excess E→C and asymmetry vs. a segment-order null | Constrained segment shuffle (see below); 10,000 surrogates | BH-FDR per family |

**Freedman–Lane.** Permute the residuals of the reduced model (without the group term), add them back to its fitted values, refit the full model, and take the PD t statistic.

**Sign-flip with nuisance.** Randomly flip the sign of each subject's reduced-model residual, refit, and take the t statistic of the intercept.

**Shared draws.** Within each section, all features use the same permutation or sign vector in each iteration.

**Constrained segment shuffle.**
- Segment order is shuffled within each trial chunk, with no two adjacent segments sharing a label.
- Labels, durations and the number of transitions are preserved.
- The null is computed exactly by enumerating admissible orders. It is identical to the P2.3 null.

**Transition inference.**
- Surrogate p (sharp null) and a one-sample t across subjects.
- Group difference: OLS with HC3 SE, adjusted for age and sex.
- Incongruent − Congruent is not re-tested here; it is P2.3's primary test family.

**Seeds and counts.** Permutations use seed 42, sign-flips seed 43, surrogates seed 42. All p-values are plus-one: (1 + #{|T\*| ≥ |T_obs|}) / (B + 1), with B = 10,000.

## Outputs

| File | Content |
|---|---|
| `results/P2_4/p2_4_fixed_subjects.csv` | Frozen sample, ΔA–E per window |
| `results/P2_4/p2_4_reproduced_results.csv` | B7/B8 on the fixed sample vs. original results |
| `results/P2_4/p2_4_permutation_tests.csv` | 26 rows: `freedman_lane` (6), `sign_flip` (18), `freedman_lane_interaction` (2) |
| `results/P2_4/p2_4_transition_surrogate.csv` | `level = population` (48 rows), `level = subject` (544 rows) |
| `figures/P2_4/B7_*.png`, `b8_*_P2_4.png` | Reproduction figures |
| `figures/P2_4/bohyeon_p2_4_{null_distributions,sign_flip,C_interaction,transition_surrogate}.png` | Null distributions and test results |

Verification checks (reproduction, seed reproducibility, statsmodels spot checks, exchangeability) are printed to the terminal.

## Key results

| Analysis | Result |
|---|---|
| Group difference (A/B) | Only **N2 ΔC** survives FWER: PD − Control = +2.46 pp, p_perm = .0006, p_FWER = .004 |
| C group × window (D) | β = −2.69 pp, p_perm = .0007 (sensitivity model .0008). Control shows N2 ΔC −1.96 pp; PD shows none (+0.44 pp); both groups are similar in theta |
| Conflict effect ≠ 0 (C) | FDR-significant only in **Control**: N2 ΔC, N2 ΔE−ΔC, theta ΔE, theta ΔE−ΔC. In All: theta ΔE and ΔE−ΔC. None in PD |
| Transitions (Step 5) | **Theta:** E→C above and C→E below the null in all conditions and groups (q ≤ .0002; also significant by subject-level t). **N2:** effects are weaker and significant only under the sharp-null surrogate test. No FDR-significant group differences |

**Caveat.** The shuffle null also removes any stimulus-locked ordering of states. Transition excess may therefore partly reflect time-locked state order rather than transition dynamics.
