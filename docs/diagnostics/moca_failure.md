# Why the EEG models detect PD but not MoCA < 26: bug or genuine null?

Diagnostic investigation, Dec 9. **Nothing was fixed, retrained into a committed file, or changed.** All checks are read-only on committed results. Models were refitted **in memory only** (same pipelines, same folds) to get per-subject out-of-fold probabilities that were never saved (Spectral, LaBraM) and to scan the C grid. Per-subject outputs went to `results/diagnostics/` (git-ignored, local only).

- `scripts/diagnostics/moca_tabular.py`: sections 1, 2, 3, 5 and 6 below (labels and joins, C grid, spectral, univariate scan, diagnosis confound, cutoff).
- `scripts/diagnostics/moca_positive_control.py`: section 4 (Cz delta/theta, Singh et al. 2023).

Short answer: **no label, join, fold or orientation bug.** The pipeline recovers a published cognitive EEG correlate in this cohort. The MoCA failure is mostly a **genuine null for the feature sets the models were given**, on a target whose ceiling is low. Two design-level problems push the numbers down further but do not create the null: EEGNet stops at epoch 1, and AUC is pooled across folds whose class balance differs. The below-chance spectral AUC is a cross-validation artifact on uninformative features, not leakage and not a reversed effect.

---

## Summary table

| # | Check | Result | Bug suspected? | Evidence |
|---|---|---|---|---|
| 1.1 | MoCA column | `moca` in `subjects.csv`, integers 9–30; `scripts/phase3_inputs.py:44,47` | no | Only one MoCA column; read with `na_values="n/a"` |
| 1.2 | Education correction | **Cannot be checked.** `subjects.csv` has no education column. The Dataset Guide says only "MoCA, 0–30" and is silent on the +1 correction | unclear | If the scores are raw, an unknown number of the **16** subjects at MoCA 25 would move to 26 (not impaired) |
| 1.3 | Target coding | `target == (moca < 26)` for all 135; 57 impaired / 78 not; 1 = impaired everywhere | no | Recomputed from `subjects.csv` |
| 1.4 | ID joins | IDs all `sub-[PC]NNN`, unique; the P/C prefix agrees with `group` for all 135; no unmatched rows | no | Phase 3 table, EEGNet OOF (both targets), LaBraM `.npz` order, spectral table |
| 1.5 | Folds | One file (`phase3_folds.csv`): 20 × 135, each subject once per repeat, 27 per fold, 11–12 impaired per fold. EEGNet uses repeat 1 (fold ids match exactly). Spectral and LaBraM use the same file | no | Every model's test fold is identical to Phase 3 |
| 1.6 | Orientation | Every saved prob is P(target = 1). AUC = `roc_auc_score(label, prob)`. EEGNet PD: mean prob 0.55 (PD) vs 0.38 (control). EEGNet MoCA: 0.417 vs 0.412 | no | Section 1 of `moca_tabular.py` |
| 2.1 | EEGNet trial → subject label | `stack()` gives every trial its subject's label (`p4b_eegnet.py:126-131`); private labelled OOF file == rebuilt labels | no | Both targets |
| 2.2 | EEGNet z-scoring, class weights | Mean/SD from fitting subjects only (`:166-169`); weights n/(2·n_c) from fitting trials (`:172-174`) | no | Code reading |
| 2.3 | EEGNet early stopping | **Best epoch = 1 in all 10 folds** (MoCA and PD). At that best epoch the MoCA validation loss is already 0.75–1.24, above ln 2 = 0.693 (a constant predictor) in all 5 folds. PD: 0.51–0.87 | **yes (design, not code)** | `results/tables/p4b_training_curves.csv`; see section 2 |
| 2.4 | Input units | EEGNet cache: per-trial SD 8–21 µV (z-scored afterwards, so the unit does not matter). LaBraM: µV / 100, as in the official repo (`engine_for_finetuning.py:64`; `make_TUAB.py` uses `get_data(units='uV')`); Rest median channel SD 9.3 µV → 0.09 | no | Section 2 |
| 2.5 | LaBraM channels and window | 62/64 channels mapped by name (I1 and I2 are not in its vocabulary). `input_chans = [0] + index + 1` matches `utils.get_input_chans`. 4-s windows = 4 time patches, within the 16-patch `time_embed` limit. 0.1–75 Hz band-pass, 60 Hz notch, 200 Hz | no | `exploratory_foundation.py:125-168` vs `external/LaBraM/modeling_finetune.py:349-366` |
| 2.6 | Spectral imputation leakage | `SimpleImputer` sits **inside** the pipeline (`exploratory_spectral.py:85-90`), so it is fitted on training folds only | no | Code reading |
| 2.7 | Spectral below chance | Repeat 1: 0.289; 20-repeat averaged: 0.176. Permutation null 0.456 [0.327, 0.587], p = 0.010. **Mechanism found:** the in-sample 4-feature fit reaches only AUC 0.518 (no signal). Leave-one-out gives **0.000** at C = 1e-3. Fresh, properly stratified 5-fold CV gives 0.33–0.37 | **no bug; artifact** | Section 3 |
| 2.8 | LogReg C at the lower bound | MoCA AUC is **flat across the whole grid** (within-fold mean 0.588–0.592). Nested choice is spread over 0.001–316. More or less regularisation changes nothing | no | Section 2 |
| 2.9 | Pooled AUC across unbalanced folds | Where folds are not balanced for the target, pooled out-of-fold AUC is biased **down**: spectral QC 110 (impaired fraction 0.29–0.55), within-PD (0.40–0.69), and the PD target (PD fraction 0.44–0.89; folds stratified on MoCA). EEG_LogReg PD at C = 1e-3: pooled repeat-averaged **0.291** vs within-fold **0.713** | **yes (evaluation design), lowers numbers** | Sections 2, 3 |
| 3 | Univariate signal | Microstate/conflict (97 features): 1 survives FDR (`simon_gev_B`, ρ −0.30, q 0.034; within PD partial ρ −0.31, q 0.25). Spectral (6): none (largest \|ρ\| 0.08). LaBraM PCs (20): none (min q 0.31). Behavior reference: Simon error rates ρ −0.36, q < 0.001 | no | Section 4 |
| 4 | Positive control (Singh 2023) | **Reproduced.** Simon Cz delta 1–4 Hz, 0.4–0.75 s, within PD: ρ = **+0.26** (p 0.011, n 94; age-partial +0.24). Evoked delta: ρ = **+0.37** (p < 0.001). Tier ordering PDD < PD-MCI < PD < control; η² 0.10 (paper 0.12) | **no: the pipeline can recover a cognitive signal** | Section 5 |
| 4b | Posterior alpha peak frequency | ρ = +0.03 (all, n 96), age-partial −0.01 within PD; no EEG-slowing signal in this table | no (null) | Section 4 |
| 5 | Diagnosis confound | Within PD, MoCA-trained EEG models score MoCA at 0.47–0.53. **PD-trained** EEG models do better on MoCA (0.57–0.62 within PD). A perfect PD detector would give MoCA AUC 0.634 in the full sample | no | Section 6 |
| 6 | Cutoff density | 71 of 135 (53%) have MoCA 24–27; 37 (27%) are at 25 or 26 | no (label noise) | Section 7 |

---

## 1. Labels, joins, folds, orientation

Every check passed (output of section 1 of `moca_tabular.py`):

- `subjects.csv` has no education column. MoCA is integer-valued. The Dataset Guide does not say whether the +1 education correction was applied, so **raw vs corrected cannot be settled from the data we have**.
- `target == (moca < 26)` for all 135. Totals are 57 / 78, by group PD 46/88 and control 11/47.
- ID format `sub-P001` / `sub-C001` everywhere: no `P001` vs `sub-P001` mix, no duplicates, no unmatched rows. LaBraM embeddings are stored in `phase3_features.csv` order.
- EEGNet out-of-fold probabilities: the same 135 IDs, with fold ids identical to repeat 1 of `phase3_folds.csv`. The git-ignored labelled copy agrees with the labels rebuilt from `subjects.csv`.
- Recomputed AUCs match the committed values exactly. For every model, AUC(prob) > AUC(1 − prob) wherever there is any signal, so no model is inverted.

## 2. Model-specific checks

### EEGNet: train and validation loss, MoCA vs PD (`results/tables/p4b_training_curves.csv`)

| Fold | MoCA train (ep 1 → 11) | MoCA val (ep 1 → 11) | PD train (ep 1 → 11) | PD val (ep 1 → 11) |
|---|---|---|---|---|
| 1 | 0.527 → 0.052 | **0.753** → 1.619 | 0.509 → 0.048 | **0.511** → 1.041 |
| 2 | 0.536 → 0.076 | **1.144** → 2.238 | 0.462 → 0.052 | **0.868** → 1.506 |
| 3 | 0.517 → 0.062 | **1.210** → 3.939 | 0.492 → 0.046 | **0.732** → 1.628 |
| 4 | 0.515 → 0.058 | **1.240** → 3.439 | 0.493 → 0.045 | **0.524** → 0.806 |
| 5 | 0.540 → 0.076 | **0.828** → 1.979 | 0.465 → 0.060 | **0.864** → 2.054 |

Validation loss is lowest at epoch 1 in all 10 runs, then rises monotonically. The training loss averaged over epoch 1 is already 0.46–0.54, and it reaches ~0.05 by epoch 11. Training is at trial level: each subject contributes ~320 trials with the same label, so the network can learn subject identity, which here is the same as learning the label.

For MoCA, even the epoch-1 checkpoint is **worse than a constant prediction** on held-out subjects (validation loss > 0.693 in every fold). For PD it is better in 2 of 5 folds.

Nothing in the code is wrong: labels, z-scoring and class weights are all correct. But validation loss is checked only at whole-epoch granularity, after ~430 gradient steps, and the untrained model (epoch 0) is never scored. So early stopping cannot catch memorisation that happens inside the first epoch. The PD signal is strong enough to survive this and the MoCA signal is not.

### LaBraM

Input preprocessing matches the official repo: band-pass 0.1–75 Hz, notch (60 Hz here, 50 Hz in the repo), 200 Hz, µV / 100. Channels are mapped by name to `standard_1020`, with `input_chans` built exactly as in `utils.get_input_chans`. The 4-s window uses 4 of the 16 available time-embedding slots (the model's own docstring example is `[B, 64, 4, 200]`). Pretrained weights load with no missing keys. The embeddings vary across subjects: median per-dimension SD 0.55, with 30–85 windows per subject. **No issue found.**

### Spectral: the below-chance AUC

| Spectral, QC sample (n = 110, 46 impaired) | Pooled repeat 1 | Mean over 20 repeats | Repeat-averaged prob | Mean within-fold AUC |
|---|---|---|---|---|
| Nested C (as committed) | 0.289 | 0.353 | 0.176 | 0.330 |
| Intercept only (training prevalence) | 0.443 | 0.445 | 0.284 | 0.473 |
| Fixed C = 0.001 | 0.387 | 0.406 | 0.221 | 0.336 |
| Fixed C = 1 | 0.269 | 0.324 | 0.189 | 0.331 |
| Fixed C = 1000 | 0.261 | 0.325 | 0.192 | 0.332 |

- Permutation null (200 shuffles, repeat 1). Pooled: 0.456 [0.327, 0.587], observed 0.289, p = 0.010. Within-fold: 0.508 [0.367, 0.652], observed 0.258, p = 0.010.
- The 135-stratified folds restricted to the 110 QC subjects have test folds of 16–27 subjects with an impaired fraction of 0.29–0.55. Across the 100 folds, the fold's test prevalence and its mean predicted probability correlate at **r = −0.85**: a training set with fewer impaired subjects predicts lower probabilities for a test fold with more. This is why the *pooled* and especially the *repeat-averaged* AUC (0.176) are much lower than the within-fold AUC.
- The within-fold AUC is still 0.33, so pooling is not the whole story. On the full 110 the 4-feature model fits in-sample AUC **0.518**, and each feature alone gives 0.48–0.49. With features this close to zero association, cross-validation has a known negative bias: removing a subject moves the fit away from that subject's label. Leave-one-out shows it in its purest form, **AUC 0.000 at C = 0.001** and 0.12–0.13 at C = 1–1000. Fresh, properly stratified 5-fold CV on the 110 gives 0.37 (C = 0.001) and 0.33 (C ≥ 1). The real labels sit below the permutation null because their in-sample association is unusually close to zero: random labels usually give in-sample fits above 0.518, which partly offsets the bias.
- Imputation is fitted inside the folds (`SimpleImputer` inside the `GridSearchCV` pipeline). There is no leakage path.

**Verdict:** an artifact of cross-validating uninformative features, made worse by fold imbalance. It is not a bug and not a reversed effect. The poster summary already reads it this way (`poster/results_summary.md:460-464`, "we did not establish the mechanism"); the mechanism is now established.

### Microstate EEG_LogReg: AUC across the C grid (fixed C inside the Phase 3 folds)

| C | MoCA rep 1 | MoCA repeat-avg | MoCA within-fold | PD rep 1 | PD repeat-avg | PD within-fold |
|---|---|---|---|---|---|---|
| 0.001 | 0.517 | 0.568 | 0.590 | 0.557 | **0.291** | 0.713 |
| 0.00316 | 0.523 | 0.583 | 0.591 | 0.664 | 0.509 | 0.714 |
| 0.01 | 0.526 | 0.593 | 0.591 | 0.695 | 0.637 | 0.716 |
| 0.0316 | 0.532 | 0.592 | 0.592 | 0.706 | 0.684 | 0.720 |
| 0.1 | 0.530 | 0.591 | 0.589 | 0.711 | 0.702 | 0.722 |
| 1 | 0.525 | 0.589 | 0.588 | 0.711 | 0.707 | 0.723 |
| 1000 | 0.525 | 0.588 | 0.588 | 0.711 | 0.706 | 0.722 |
| nested (committed) | 0.520 | 0.589 | 0.586 | 0.697 | 0.688 | 0.716 |

The values for C = 3.16 to 316 equal C = 1 to 3 decimals; they are in `results/diagnostics/c_grid_eeg_logreg.csv`.

- Nested choice of C over the 100 outer folds. MoCA: 0.001 ×21, 0.003 ×10, 0.01 ×8, 0.03 ×12, 0.1 ×14, 0.3 ×5, 1 ×14, 3 ×8, ≥30 ×8. PD: spread similarly.
- **MoCA:** flat at ~0.59 within-fold for every C. The lower-bound choice is a symptom of no signal (the inner CV cannot tell the C values apart), not its cause.
- **PD:** at small C the pooled AUC collapses (0.291 repeat-averaged at C = 0.001) while the within-fold AUC stays at 0.71. This is the fold-prevalence artifact again: the folds are stratified on MoCA, so the PD fraction per test fold ranges from 0.44 to 0.89. It pulls the committed PD numbers down a little (nested 20-repeat mean 0.651 vs 0.699 at C ≥ 1). It is not relevant to the MoCA null, because MoCA folds are balanced (within-fold 0.586 ≈ pooled 0.589).

## 3. Univariate signal (all 135, and within PD with age-adjusted partial Spearman; BH-FDR within each set)

Full table: `results/diagnostics/univariate_scan.csv`.

**Microstate K5 + conflict (97 features).** The only q < 0.05 is `simon_gev_B` versus continuous MoCA (all 135). No feature reaches q < 0.05 for AUC, nor within PD.

| Feature | ρ all | q | AUC all | q | Partial ρ PD (age) | p | q | AUC PD |
|---|---|---|---|---|---|---|---|---|
| simon_gev_B | −0.303 | **0.034** | 0.674 | 0.057 | −0.305 | 0.004 | 0.251 | 0.678 |
| simon_gev_A | −0.241 | 0.158 | 0.638 | 0.154 | −0.156 | 0.149 | 0.468 | 0.564 |
| simon_cov_B | −0.220 | 0.158 | 0.612 | 0.187 | −0.252 | 0.019 | 0.251 | 0.639 |
| simon_trans_C_to_E | +0.219 | 0.158 | 0.387 | 0.187 | +0.180 | 0.096 | 0.351 | 0.428 |
| simon_conflict_n2_C | −0.215 | 0.158 | 0.628 | 0.187 | −0.254 | 0.018 | 0.251 | 0.605 |
| simon_meandur_C | +0.215 | 0.158 | 0.354 | 0.127 | +0.246 | 0.022 | 0.251 | 0.353 |
| simon_trans_A_to_C | +0.178 | 0.224 | 0.404 | 0.250 | +0.265 | 0.013 | 0.251 | 0.356 |
| simon_occ_B | −0.212 | 0.158 | 0.618 | 0.187 | −0.253 | 0.018 | 0.251 | 0.648 |
| simon_trans_D_to_B | −0.210 | 0.158 | 0.616 | 0.187 | −0.263 | 0.014 | 0.251 | 0.663 |
| simon_meandur_B | −0.210 | 0.158 | 0.583 | 0.321 | −0.243 | 0.023 | 0.251 | 0.623 |

Of the five EEG_LogReg features, only `simon_conflict_n2_C` appears in this top 10. The Rest features the models use (`rest_cov_E`, `rest_cov_B`) are not in it. The weak signal there is in **Simon** B/C dynamics, which no model received as such.

**Spectral (P2.8, QC 110; 6 features): nothing.** Alpha peak frequency ρ +0.03 (all, n 96), age-partial −0.01 within PD. Exponent ρ +0.005, offset −0.03, peak height +0.03; all q > 0.93. The 14 subjects with no alpha peak are 57% impaired vs 42% overall (not tested).

**LaBraM embedding, PCA 20 (fitted on the 135, descriptive): nothing.** Largest: PC6 ρ −0.19 (all), PC14 partial ρ −0.26 within PD; min q 0.31.

**References (non-EEG).** Simon incongruent error rate ρ −0.36 (q < 0.001), AUC 0.69; five of seven behavior features reach q < 0.05. Age AUC 0.65; sex ρ −0.23.

## 4. Positive control: cue-evoked midfrontal delta/theta (Singh et al. 2023)

**What the paper did** (Singh et al., *JNNP* 94:945–953, 2023, doi [10.1136/jnnp-2022-330154](https://doi.org/10.1136/jnnp-2022-330154), same Iowa cohort; retrieved from PubMed Central):

- single-trial Morlet power at Cz, 1–50 Hz, 3–10 cycles, dB vs −0.3 to −0.2 s;
- Simon tf-ROI 0.4–0.75 s;
- Simon delta: main effect of cognitive group, η² 0.12;
- the reported ρ = 0.34 with MoCA is for **PC1 of RT + delta/theta across all three tasks**, not the Simon delta alone.

**What we computed.** The same wavelet settings on our Simon lock-cue epochs (correct trials, NOT badEpoch, RT 150–1500 ms; both conditions; mirror-padded), in two windows: 0–0.5 s (as the brief asked) and 0.4–0.75 s (the paper's ROI). Values are Spearman ρ with MoCA (age-partial in brackets).

| Feature (dB vs baseline) | PD, all eligible (n 94) | PD, Phase 3 (n 88) | All Phase 3 (n 135) | Controls (n 47) |
|---|---|---|---|---|
| Total delta 0.4–0.75 s | **+0.26** p 0.011 (+0.24, p 0.023) | +0.25 p 0.020 | +0.25 p 0.004 | +0.07 |
| Total theta 0.4–0.75 s | +0.17 p 0.09 | +0.18 p 0.09 | +0.26 p 0.002 | +0.18 |
| Total delta 0–0.5 s | +0.19 p 0.07 | +0.17 p 0.11 | +0.17 p 0.045 | −0.02 |
| Total theta 0–0.5 s | +0.09 p 0.38 | +0.10 p 0.37 | +0.14 p 0.11 | −0.07 |
| Evoked delta 0.4–0.75 s | **+0.37** p < 0.001 (+0.35, p 0.001) | +0.33 p 0.002 | +0.27 p 0.002 | +0.12 |
| Evoked theta 0–0.5 s | +0.25 p 0.014 | +0.21 p 0.045 | +0.19 p 0.026 | +0.02 |

Delta power in the paper's ROI, by cognitive tier (PD MoCA ≥ 26 / 22–25 / < 22, plus controls), in dB:

| Tier | n | Delta 0.4–0.75 s, mean (SD) |
|---|---|---|
| PDD (< 22) | 17 | +1.55 (1.68) |
| PD-MCI (22–25) | 34 | +1.99 (1.61) |
| PD (≥ 26) | 43 | +2.67 (1.55) |
| Control | 47 | +3.19 (2.16) |

4-group ANOVA: F 4.86, p 0.003, **η² 0.096** (paper 0.12). Theta: η² 0.104.

**Verdict:** the direction, the tier ordering and the effect size reproduce in our epochs, from our loader, with our labels. The paper's PC1 also included RT and the other two tasks, so ρ ≈ 0.26 (single task, single band, total power) against 0.34 is in line. There was no signal in controls, as in the paper.

Absolute power (no baseline) does **not** reproduce; it even reverses sign for theta (ρ −0.29 in PD). The signal is the cue-related *change*, not broadband level. The 0–0.5 s window is weaker than the paper's 0.4–0.75 s.

**This rules out a broken pipeline:** the same data, labels and loaders carry a cognitive signal of the expected size. None of our models was given this feature. EEGNet sees −0.2 to 0.8 s at all channels, Cz included, but it memorises subjects within epoch 1 (section 2).

## 5. Diagnosis confound: saved out-of-fold probabilities scored within groups

| Prediction | AUC MoCA, all (135; 57) | Within PD (88; 46) | Within controls (47; 11) | AUC PD vs ctrl | ρ with MoCA in PD |
|---|---|---|---|---|---|
| EEG_LogReg, MoCA-trained, 20-rep avg | 0.589 | 0.531 | 0.556 | 0.712 | −0.12 |
| EEG_LogReg, MoCA-trained, repeat 1 | 0.520 | 0.465 | 0.495 | 0.659 | +0.03 |
| EEGNet, MoCA-trained, repeat 1 | 0.524 | 0.469 | 0.619 | 0.567 | −0.01 |
| LaBraM probe, MoCA-trained, 20-rep avg (refit) | 0.612 | 0.532 | 0.654 | 0.749 | −0.08 |
| Spectral, MoCA-trained, 20-rep avg (refit; QC 110; 46) | 0.176 | 0.173 (71; 36) | 0.162 (39; 10) | 0.462 | +0.44 (anti-learning) |
| **EEGNet, PD-trained, repeat 1** | 0.614 | **0.568** | 0.598 | 0.734 | −0.17 |
| **EEG_LogReg, PD-trained, 20-rep avg** | 0.634 | **0.596** | 0.606 | 0.688 | −0.19 |
| **LaBraM probe, PD-trained, 20-rep avg (refit)** | 0.652 | **0.624** | 0.510 | 0.749 | −0.21 |
| M0 (age, sex, group), MoCA-trained, 20-rep avg | 0.723 | 0.685 | 0.694 | 0.904 | −0.27 |
| Group label itself | 0.634 | (0.5) | (0.5) | 1.000 | — |

- With diagnosis held fixed, **no MoCA-trained EEG model separates MoCA < 26 within PD** (0.47–0.53). Within controls there are only 11 impaired subjects, too few to read.
- The **PD-trained** EEG models rank MoCA better than the MoCA-trained ones, overall (0.61–0.65) and within PD (0.57–0.62). The EEG carries some cognition-related, disease-related variance, but training on the noisy binary MoCA label does not find it, while training on the clean PD label does.
- PD vs control is an easier target: binary and noise-free, with a larger effect, and P(impaired | PD) = 0.52 vs 0.23 in controls. A *perfect* PD detector would reach only AUC 0.634 for MoCA < 26. "Detects PD, not MoCA" is therefore partly expected and does not by itself point to a bug.
- The committed within-PD Phase 3 models use the 135 folds restricted to PD (12–24 subjects, impaired fraction 0.40–0.69), so the pooled-AUC artifact also lowers them slightly.

## 6. MoCA near the cutoff

| MoCA | ≤ 21 | 22 | 23 | 24 | 25 | **26** | 27 | 28 | 29 | 30 |
|---|---|---|---|---|---|---|---|---|---|---|
| PD | 13 | 6 | 7 | 9 | 11 | 12 | 10 | 12 | 6 | 2 |
| Control | 0 | 2 | 1 | 3 | 5 | 9 | 12 | 10 | 2 | 3 |

- 71 of 135 (53%) score 24–27, and 37 (27%) score exactly 25 or 26, one point either side of the cut. MoCA test–retest differences of 1–2 points are common, and the education correction (item 1.2) is unknown. Many labels near the cut are close to a coin flip.
- How much AUC a feature can reach on this binary cut, given its rank correlation with continuous MoCA (simulated, n = 135, 2000 draws):

| ρ with MoCA | Expected AUC [95%] |
|---|---|
| 0.10 | 0.545 [0.447, 0.642] |
| 0.20 | 0.592 [0.497, 0.687] |
| 0.30 | 0.637 [0.547, 0.725] |
| 0.34 | 0.655 [0.562, 0.744] |
| 0.50 | 0.730 [0.646, 0.812] |

So even the published-strength cognitive correlate (ρ ≈ 0.26–0.34) would give an AUC of only ~0.62–0.66, with a lower CI bound near 0.55. The features we used have ρ ≈ 0–0.2, so an AUC of 0.52–0.61 is exactly what this table predicts.

---

## Confirmed or suspected bugs, ranked

**No coding bug was found in labels, joins, folds, orientation, scaling or leakage.** The items below are evaluation or design issues. Each one pushes the numbers *down*; none can manufacture a MoCA null that would otherwise be a positive result.

1. **EEGNet: early stopping cannot prevent within-epoch memorisation (design).**
   - Where: `scripts/p4b_eegnet.py:183-206`. The loop evaluates validation loss only after each full epoch (~430 steps) and never scores the untrained model, so the "best epoch" is always ≥ 1. Training is at trial level (`:126-131`, `:163`, as pre-specified in `config.yaml` → `phase4.eegnet.training.level`).
   - Evidence: best epoch = 1 in 10/10 runs. For MoCA, the validation loss at the chosen checkpoint is worse than a constant predictor in 5/5 folds.
   - Effect: EEGNet's MoCA result is uninformative about whether a deep model *could* learn MoCA. It is not evidence of a bug in the data.
2. **Pooled out-of-fold AUC across folds with unequal class balance (evaluation).**
   - Where: `scripts/exploratory_spectral.py:95-101` (135-stratified folds restricted to the QC 110); `scripts/phase3_models.py:84-96` (within-PD sample); `scripts/p4b_compare.py:75-85` and `scripts/exploratory_foundation.py:201-215` (PD target on folds stratified for MoCA).
   - Evidence: per-fold prevalence vs mean prediction r = −0.85 (spectral). EEG_LogReg PD at C = 0.001: pooled repeat-averaged 0.291 vs within-fold 0.713.
   - Effect: lowers Spectral, within-PD and PD-target AUCs. Negligible for the main MoCA analysis, whose folds are stratified on MoCA (pooled 0.589 vs within-fold 0.586).
3. **Spectral "below chance" is a CV artifact on null features (interpretation, not code).**
   - Where: `scripts/exploratory_spectral.py:93-107`.
   - Evidence: in-sample AUC 0.518, leave-one-out 0.000 at C = 0.001, fresh stratified folds 0.33–0.37, imputation correctly inside the folds.
   - Effect: report it as "no signal", never as a reversed effect. The 20-repeat *averaged* value (0.176) is the most biased of all the summaries and should not be shown as a model's performance.
4. **MoCA education correction unknown (data, unresolvable here).** There is no education column in `subjects.csv` (used at `scripts/phase3_inputs.py:44,47`). It affects at most the 16 subjects at MoCA 25. Label noise, not a bug.
5. **The feature choice leaves out the one known cognitive EEG signal (design, not a bug).** Phase 3 features are fixed in `config.yaml` → `phase3.models` and `scripts/phase3_inputs.py:32-35`. Cue-evoked Cz delta at 0.4–0.75 s carries ρ ≈ 0.26–0.37 with MoCA within PD in this cohort; it was never a model input.

## Verdict

**Genuine null for the features used, not a bug.** Labels, ID joins, folds, probability orientation, scaling, LaBraM preprocessing and imputation are all correct. Through the same loaders and labels, the pipeline reproduces the published cue-evoked midfrontal delta–MoCA association within PD: ρ +0.26 (evoked +0.37), with Singh et al.'s tier ordering and a similar η².

The features the models were given carry almost no MoCA information. Rest spectral parameters, alpha peak frequency and LaBraM rest embeddings are flat. In the microstate set, a single Simon GEV feature survives FDR (all 135 only) and none survives within PD.

Once diagnosis is held fixed, no MoCA-trained model separates MoCA < 26 within PD. The target itself caps what is achievable: a binary cut through the densest part of the distribution, 27% of subjects within one point of it, an unknown education correction, and a ceiling of about AUC 0.63–0.66 even for a published-strength correlate.

Two design issues make the observed numbers worse than the features alone would: EEGNet memorises subjects within its first epoch, and AUC is pooled across class-imbalanced folds in the restricted samples. Neither would turn the MoCA result positive. The below-chance spectral AUC is a cross-validation artifact on uninformative features, not leakage.
