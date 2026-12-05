# Results summary for the poster

Every number the poster may use. All values were **read from committed files on `main`** (no reruns). Each row gives the claim, the value, the source file, and the commit that produced it ("last" = the commit that last changed the file, when that was a rename or re-save).

Units: coverage in **percentage points (pp)** unless stated. CI = 95% CI. q = Benjamini–Hochberg. Checked on 2026-12-05 against `main` at `ce76159`.

Values the user asked to verify are marked ✅ (match) or ⚠️ (see **Discrepancies** at the end).

---

## 0. Subject flow

Source: `results/tables/subject_flow.csv` (commit `3a1991a`, last `b5d1d46`); membership per subject in `results/tables/samples.csv` (`3a1991a`).

| Step | N | PD / Control | Removed | Check |
|---|---|---|---|---|
| Rest recording | 149 | 100 / 49 | | ✅ |
| Has Simon recording | 147 | 99 / 48 | sub-C023, sub-P096 (no Simon) | ✅ |
| Simon trial status not "exclude" (paired Rest + Simon rules) | 141 | 94 / 47 | 6 (`trials_simon == exclude`) | ✅ ⚠️ wording, see D1 |
| After K = 5 recording QC (template GEV robust z < −3) | 139 | 92 / 47 | sub-P001 (Rest), sub-P048 (Simon) | ✅ |
| ≥ 40 kept trials per Simon condition (conflict sample) | 136 | 89 / 47 | sub-P008, sub-P025, sub-P036 | ⚠️ missing in the chain, see D1 |
| Sex recorded F/M → **Phase 3 / P4b prediction sample** | **135** | 88 / 47 | sub-P069 | ✅ |
| Oddball, after K = 5 QC | 143 | 95 / 48 | | ✅ (test N 142, see D2) |
| Interval Timing, after K = 5 QC | 137 | 92 / 45 | | ✅ (test N 136, see D2) |
| Prediction target: MoCA < 26 in the 135 | 57 impaired | | | `phase3_model_comparison.csv` |

---

## Finding 1: E across tasks (and B in PD)

Source: `results/features/p4a_generalization.csv` (commit `b5d1d46`, script `scripts/p4a_stats.py`).
Task − Rest: mean change, bootstrap CI, sign-flip p (10,000 flips). PD − control: OLS with age + sex, HC3 CI and p. q = BH over the 10 tests per task (Simon computed with the same code as a reference).

| Claim | Task | Estimate (pp) | CI | p | q | N (PD/C) | Check |
|---|---|---|---|---|---|---|---|
| E coverage rises from Rest | Simon | **+1.80** | [+0.66, +2.87] | 0.0022 | 0.0055 | 139 (92/47) | ✅ |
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
| C falls from Rest in all tasks | Simon −3.00 (q 0.029), Oddball −2.98 (q 0.053), Timing −3.54 (q 0.020) |
| B falls from Rest in Oddball and Timing | Oddball −1.64 (q 0.036), Timing −1.71 (q 0.020); Simon −0.80 (q 0.35) |
| Timing only | D up from Rest +2.52 (q 0.005); PD higher A +4.94 (q 0.020); PD lower D −4.37 (q 0.035) |

### K = 4 sensitivity (descriptive, no tests)

Source: table in `PROGRESS.md` (Phase 4a, "K4 side by side", commit `0305172`). No committed CSV of this table; I recomputed the means from the committed feature files `results/features/microstates_task_K4.csv`, `microstates_oddball_K4.csv`, `microstates_timing_K4.csv` (commit `0305172`; Simon/Rest K4 from `fc43817`/`36aea78`) and **all 24 values match**. 'Central' is the K = 4 map that stands for E (K4 Central vs. K5 E |r| = 0.986). PD − control = raw group means, no covariates.

| Task | N (pairs / task) | Central: Task − Rest | Central: PD − control | B: PD − control | Check |
|---|---|---|---|---|---|
| Simon | 138 / 140 | +2.29 | −4.19 | +3.50 | ✅ same direction as K5 |
| Oddball | 139 / 141 | +3.45 | −6.64 | +2.12 | ✅ |
| Timing | 136 / 137 | +2.31 | −3.67 | +1.99 | ✅ |

---

## Finding 2: conflict-related C suppression in the N2 window

Source: `P2_4_bohyeon/results/p2_4_permutation_tests.csv` (commit `2f756b2`, script `P2_4_bohyeon/src/P2_4_permutation_tests.py`). N2 window = 200–350 ms after the Simon cue (`config.yaml`, `simon_conditions.windows_ms.n2: [200, 350]`; theta `[400, 750]`). ΔC = P(C | incongruent) − P(C | congruent), in proportion units (×100 = pp). N = 136 (89 PD / 47 control).

| Claim | Estimate | Statistic | p (perm) | Multiplicity | Check |
|---|---|---|---|---|---|
| **PD − control difference in ΔC, N2** (age + sex adjusted) | **+2.46 pp** (SE 0.74) | HC3 t = 3.33 | 0.0006 | **p_FWER = 0.0041** (Freedman–Lane, max-T over 6 tests: ΔC, ΔE, ΔE−ΔC × N2, theta; 10,000 perms) | ✅ (D5 on method name) |
| Controls suppress C at N2 (ΔC vs. 0) | **−1.96 pp** (SE 0.61) | t = −3.23 | 0.0020 | q = 0.012 (BH over 12) | |
| PD do not (ΔC vs. 0) | +0.44 pp (SE 0.43) | t = 1.03 | 0.31 | q = 0.46 | |
| Pooled (all 136) ΔC at N2 | −0.39 pp | t = −1.08 | 0.29 | q = 0.35 | |
| PD − control ΔE, N2 | −0.43 pp | t = −0.66 | 0.52 | p_FWER 0.94 | |
| Controls: E increases with conflict in theta window (400–750 ms) | +1.48 pp | t = 3.30 | 0.0013 | q = 0.012 | |
| PD − control ΔE, theta | −1.35 pp | t = −2.29 | 0.019 | p_FWER 0.087 (n.s.) | |

Same effect, other p-values in the repo (choose one for the poster; see D6):

| Source | Value |
|---|---|
| `1115 bohyeon/state_prob/state_congruency_group_stats.csv` (commit `5e42983`) and figure `state_congruency_group_n2.png` | PD − control ΔC N2 = +2.46 pp [+1.02, +3.91], p = 0.00085, **q = 0.013** (BH over 15 state × window tests) |
| Same P2.4 file, column `p_fdr_parametric_step1` | q = 0.0051 (BH over 6, parametric) |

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
| | EEG_LogReg | **0.520** | [0.422, 0.615] | 0.256 | | ✅ value; ⚠️ name, D3 |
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
| Our K5 maps vs. Zanesco 2020 K5 (59 common channels) | A 0.969, B 0.972, C 0.974, D 0.937, **E 0.868** | ✅ |
| Our E best match is their E; runner-up | E 0.868 vs. D 0.431 (gap 0.437) | |
| Rest-only / Simon-only E vs. Zanesco 2020 E | 0.815 / 0.905 | |
| Zanesco 2021a K6 (62 channels): our E vs. their E | 0.843 (runner-up F 0.775) | ⚠️ D9 |
| Internal: Rest-only E vs. Simon-only E; K4 Central vs. K5 E | 0.948; 0.986 (`PROGRESS.md`, recomputed Nov 15 from `results/templates/`) | |

---

## Discrepancies

No **value** listed in the request differs from the files: every number above matches when rounded as given. These are naming, sample, method-wording, and figure issues to settle before the poster numbers are final. I did not change anything to resolve them.

| # | Item | What the request / text says | What the files say | Suggested fix |
|---|---|---|---|---|
| D1 | Subject flow chain | 149 → 147 → **141 after label exclusion** → 139 → **135** | 147 → 141 is removal for **Simon trial status `exclude`** (6 subjects), not a label exclusion. Between 139 and 135 there are two steps: **136** (3 removed for < 40 kept trials per Simon condition) and **135** (sub-P069, sex not recorded as F/M) | Call it "trial-quality exclusion" and show 139 → 136 → 135 on the flow diagram. Finding 2 uses N = 136 |
| D2 | Oddball / Timing N | Oddball 143, Timing 137 | Those are the task samples after QC. **Tests use 142 (Oddball) and 136 (Timing)** (paired with Rest after QC; sex-complete) | Give the test N next to each Finding 1 result |
| D3 | P4b model name | "EEG_only 0.520" | Renamed **EEG_LogReg** in `4c3b349`; value 0.520 unchanged | Use "EEG_LogReg" (or "logistic on EEG features") on the poster |
| D4 | PD higher B in Timing | Listed alongside significant results | Timing B: +2.56, p 0.043, **q 0.054 (not significant after BH)** | Keep the wording "same direction in Timing", as `novelty.md` already does |
| D5 | Conflict test method | "permutation p_FWER 0.004" | `config.yaml` (`simon_conditions.permutation_test`) specifies a **paired cluster-based** test. That is the time-resolved test behind the time-course figure (pooled, incongruent vs. congruent). p_FWER 0.0041 comes from a different test: a **Freedman–Lane permutation with max-T over 6 window-mean tests** (PD − control) | Name both on the poster: "window means: Freedman–Lane permutation, FWER over 6 tests"; "time course: paired cluster permutation" |
| D6 | Several p-values for the N2 ΔC group effect | p_FWER 0.004 | Also q = 0.013 (Bohyeon's state × window BH, printed on `state_congruency_group_n2.png`) and q = 0.0051 (parametric BH over 6) | Quote one (p_FWER = 0.004) and make any figure caption agree |
| D7 | Conflict time-course figure | "Simon conflict time course (C/E, with clusters)" | `seonwoo_conflict_timecourse.png` is **pooled over all subjects (N = 137, not 136)**, not split by group. Its C cluster is at **≈ 345–515 ms**, i.e. **outside** the 200–350 ms N2 window; its E cluster is ≈ 460–580 ms | Do not caption it as showing the N2 group effect. Pair it with `state_congruency_group_n2.png` (by group, N2 window), or regenerate it by group |
| D8 | "Briefly suppress C 200–350 ms" (novelty.md, contribution 1) | Suggests a time-resolved effect | The test is on the **mean over a pre-specified window**; no time-resolved group test exists. In the pooled time course, C suppression is later (≈ 345–515 ms) | Consider "suppress C in the pre-specified N2 window (200–350 ms)". `novelty.md` is kept verbatim as requested |
| D9 | Zanesco 2021a | — | `P2_1/README_EN.md` notes the file `Zanesco 2021a.set` is from a **meditation** paper, not the SART paper | Cite Zanesco 2020 K5 (|r| = 0.868) as the main normative match |
| D10 | "Holds with K = 4" | Contribution 2 | K = 4 results are **descriptive only** (raw means, no covariates, no tests). There is **no K = 4 conflict (N2 ΔC) file**, so K = 4 covers Finding 1 only. No committed CSV of the K4 table (values only in `PROGRESS.md`; recomputed here, all match) | Say "same direction with K = 4 (descriptive)" |
| D11 | Phase 3 AUC versions | "AUCs M0–M3" | Three versions exist: repeat-averaged probabilities (primary), mean over 20 repeats, and repeat 1 (used for the P4b comparison: M0 0.708 … M3 0.674) | Use repeat-averaged in Finding 3 and repeat 1 only in the EEGNet comparison. Label which one each figure shows |
| D12 | Uncommitted copies | — | `P2_4_updated/` (untracked) has the same p_FWER 0.0041 plus two new group × window interaction rows (ΔC theta − N2, PD − control −2.69 pp, p_perm 0.0007). It is not on `main`, so it has no commit | Commit it first if the poster uses the interaction |
