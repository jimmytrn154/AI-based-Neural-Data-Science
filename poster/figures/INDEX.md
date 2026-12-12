# Poster figures

## Print figures (use these): `print/`

Made by `scripts/poster_figures.py` from committed results only (no new analyses). The model-comparison panels also draw the exploratory results added Dec 6 (`results/exploratory/`), marked as exploratory (hollow markers). Run from the repo root:

```bash
.venv/bin/python scripts/poster_figures.py
```

Each figure is saved as **vector PDF + SVG** and a **300-dpi PNG** (the file to upload to Canva), at its real print size: the size of its slot in the Canva layout (`content_plan.md`, Dec 8). Place it at that size in Canva, unscaled. Style is shared across all figures:
- **Sans-serif text (Arial):** axis labels 28 pt, ticks 24 pt, panel titles 32 pt, annotations ≥ 22 pt; lines ≥ 3 pt.
- **Colors (Okabe-Ito, colorblind-safe):** PD = vermillion, control = blue; states A = orange, B = sky blue, C = green, D = pink, E = purple.

After drawing, the script checks every number drawn or annotated against `poster/results_summary.md` and stops on any mismatch. All ten figures pass (369 numbers in total). `scripts/poster_figures.py fig_subset_stability` makes one figure only.

| File (`print/…`) | Width | Print size (cm) | PNG pixels (300 dpi) | Source data (commit) | Caption (one line) |
|---|---|---|---|---|---|
| `fig_templates_K5` | full | 78.0 × 21.8 | 9212 × 2580 | `results/templates/templates_K5.fif` (`36aea78`) | The five shared microstate maps (K = 5, A–E), fitted on Rest + Simon of 139 people; map polarity is arbitrary. |
| `fig_subject_flow` | half | 38.0 × 43.2 | 4488 × 5100 | `results/tables/subject_flow.csv` (`b5d1d46`) | Participant flow: 149 → 147 (Simon recorded) → 141 (Simon trial-status exclusion) → 139 (recording QC) → 136 (≥ 40 trials/condition) → 135 (complete covariates; prediction); Oddball 143 and Timing 137 use the same templates (tests on 142 and 136). Note: the conflict analyses use 136 people = the 135 + sub-P001 (results_summary D13). |
| `fig_E_across_tasks` | full | 78.0 × 14.0 | 9212 × 1653 | `results/features/p4a_generalization.csv` (`b5d1d46`) | Task − Rest coverage difference (left) and PD − control difference, age + sex adjusted (right), per state for Simon, Oddball and Timing; bars are 95% CIs; filled markers q < 0.05 (BH within task). |
| `fig_conflict_N2_by_group` | half | 38.0 × 14.0 | 4488 × 1653 | per-subject ΔC from `seonwoo_S1-S6_review/results/features/conflict.csv` (`80bfae8`); test from `P2_4_bohyeon/results/p2_4_permutation_tests.csv` (`2f756b2`) | Conflict effect on C in the N2 window (200–350 ms), incongruent − congruent: controls show lower C occupancy, PD do not (PD − control +2.46 pp, p_FWER = 0.004, Freedman–Lane permutation, max-statistic over 6 tests); dots = people, markers = mean ± 95% CI. |
| `fig_conflict_timecourse_pooled` | half | 38.0 × 38.1 | 4488 × 4500 | `seonwoo_S1-S6_review/results/figures/seonwoo_state_probabilities.csv` and `…/stats/seonwoo_conflict_clusters.csv` (`80bfae8`) | Incongruent − congruent probability of C and E over time, **groups pooled (N = 137)**, mean ± SEM; black bars = significant clusters (paired cluster permutation; C 348–512 ms, E 464–576 ms); grey = N2 window. |
| `fig_prediction` | half | 38.0 × 53.3 | 4488 × 6300 | `results/features/phase3_model_comparison.csv`, `results/features/p4b_eegnet_vs_logistic.csv` (`4c3b349`); `results/exploratory/foundation_probe.csv`, `spectral_baseline.csv` (`88dd3a8`) | Top: nested models M0–M3, **repeat-averaged** AUC (bar = range over 20 CV repeats; no CI committed, D14) and primary ΔAUC M3 − M2 = −0.011 [−0.051, +0.028]. Bottom: the `fig_model_comparison` panels (replace the Dec 5 EEGNet-vs-EEG_LogReg panel). |
| `fig_model_comparison` | half | 38.0 × 18.5 | 4488 × 2185 | as the bottom of `fig_prediction` | **Superseded Dec 9 by `fig_model_comparison_v2` (v1 values; Spectral drawn as the 20-repeat averaged AUC, which the v2 reporting rule bans).** EEG-only models for MoCA < 26 (left) and PD vs. control (right): EEG_LogReg (microstates), Spectral, EEGNet, LaBraM probe; AUC with 95% bootstrap CI, repeat 1 (N = 135) except Spectral (20-repeat averaged, n = 110, P2.8 QC). Hollow = exploratory (Spectral, LaBraM). Band: M0 (age, sex, group) 0.708 [0.614, 0.793] for MoCA; dashed band: age + sex 0.618 [0.519, 0.710] for PD (M0 contains group, the label). Dashed line = chance. |
| `fig_model_comparison_v2` | half | 38.0 × 18.5 | 4488 × 2185 | `results/exploratory/model_comparison_matched.csv`, `mc_prespecified_delta.csv` (Dec 9; `scripts/poster_fig_model_comparison.py`) | **Replaces `fig_model_comparison` in slot 6.** Matched inputs (62 ch), evaluation v2, repeat 1, N = 135. MoCA < 26 (left), PD vs. control (right). Top: the pre-specified EEG_LogReg (Rest + Simon) and EEGNet (Simon), filled, with their paired Δ; below: exploratory models, hollow. Columns: AUC and Δ + EEG (baseline + EEG minus baseline; * paired CI excludes 0; † EEGNet by stacking). Band = M0 (MoCA) / age + sex (PD). Annotation text is 13–16 pt and the footnote 10 pt (below the 22 pt rule, to fit the slot): move the footnote into the Canva caption if needed. |
| `fig_model_comparison_matched` | full | 78.0 × 44.0 | 9212 × 5196 | `results/exploratory/model_comparison_matched.csv` (Dec 9) | Full matched comparison: rows = model, columns = Rest / Simon / Rest + Simon, AUC with CI and mean within-fold AUC, baseline band; right: incremental Δ AUC with paired CI. Handout / Q&A, not in the poster layout. |
| `fig_subset_stability` | 55 cm | 55.0 × 16.0 | 6496 × 1889 | `results/k_validation/subset_stability_summary.csv` (`e154ef4`) | Subset stability of the group templates (10 group-stratified subsets per n; n = all = official fit). Left: share of K = 4 fits whose 4th map is E/Central-like (right axis: D-like) for shared, Rest-only and Simon-only maps. Right: K = 5 median \|r\| of D and E with the official maps (band = IQR, shared maps). Section 3c of the poster. |
| `fig_K_progression` | half | 38.0 × 18.0 | 4488 × 2125 | `results/templates/templates_K4_draft.fif`, `templates_K4.fif`, `templates_K5.fif` (`36aea78`) | Group maps of the 15-person draft fit (K = 4), the full-cohort K = 4 and K = 5, in the K = 5 columns A–E: the draft has no E (best match C, \|r\| 0.474), the full-cohort K = 4 has no D (inside C, 0.882), K = 5 has both. Numbers = \|r\| with the K = 5 map of the column; polarity aligned to K = 5. Section 3a. |
| `fig_K_embedding_stacked` | half | 38.0 × 16.0 | 4488 × 1889 | same `.fif` files; maps, labels, polarity, distance and embedding settings from `template_analysis/code/template_cluster_separation.py` | Per-subject maps the clustering was fit on (in-sample; illustration only), K = 4 (552 maps, top) and K = 5 (695, bottom), each with PCA, UMAP and t-SNE: at K = 4, C and D form one state (C+D; Central = E); at K = 5 they separate. UMAP/t-SNE distances are not meaningful. Section 3b; replaces the PCA-only `fig_K_embedding` (Dec 8). |

Not drawn yet: the **group × window interaction** p (p_perm 0.0007) in `fig_conflict_N2_by_group`. It is not committed (`results_summary.md` D12). When it is, add it as one more annotation and one row in `results_summary.md`.

## Superseded screen-resolution copies (do not print)

The Dec 5 copies of the original figures. They are kept for reference only; none reaches 300 dpi at poster size. `state_congruency_group_n2.png` was removed: its q = 0.013 conflicts with reporting p_FWER only (D6).

| File | Replaced by | Original location |
|---|---|---|
| `chuong_templates_K5.png` | `print/fig_templates_K5` | `results/figures/` |
| `chuong_p4a_generalization.png` | `print/fig_E_across_tasks` | `results/figures/` |
| `seonwoo_conflict_timecourse.png` | `print/fig_conflict_timecourse_pooled` | `seonwoo_S1-S6_review/results/figures/` |
| `chuong_phase3_auc.png`, `chuong_p4b_eegnet.png` | `print/fig_prediction` | `results/figures/` |
| `subject_flow.csv` | `print/fig_subject_flow` | `results/tables/subject_flow.csv` |
