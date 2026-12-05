# Candidate figures

These are copies of existing figures. The originals are untouched, and nothing was regenerated.

Print check: a figure is ≥ 300 dpi at its poster width if its pixel width is at least **4,488 px for a half-width panel (≈ 38 cm)** or **9,213 px for full width (≈ 78 cm)**. Effective dpi = pixel width ÷ (panel width in inches).

| File | Shows | Source script (original path) | Commit | Pixels (w × h) | Saved dpi | Planned width | Effective dpi at half / full | ≥ 300 dpi? | Action |
|---|---|---|---|---|---|---|---|---|---|
| `chuong_templates_K5.png` | 5 shared template maps A–E (K = 5) | `notebooks/chuong_template_figures.py` (also `notebooks/chuong_final_templates.py`); original `results/figures/chuong_templates_K5.png` | `36aea78` | 2199 × 467 | 150 | Full (or half, in Methods) | 147 / 72 | ❌ | **Regenerate at print size** (vector PDF/SVG preferred) |
| `chuong_p4a_generalization.png` | Finding 1: Task − Rest and PD − control coverage, Simon / Oddball / Timing | `scripts/p4a_stats.py`; original `results/figures/` | `b5d1d46` | 2200 × 880 | 200 | Full | 147 / 72 | ❌ | **Regenerate at print size** |
| `seonwoo_conflict_timecourse.png` | Simon conflict time course, P(A–E) by condition and incongruent − congruent, cluster bars (C, E); pooled N = 137 | `seonwoo_S1-S6_review/notebooks/seonwoo_conflict_stats.py` (inputs from `seonwoo_conflict_features.py`); original `seonwoo_S1-S6_review/results/figures/` | `80bfae8` | 2340 × 1908 | 180 | Half | 156 / 76 | ❌ | **Regenerate at print size**. Pooled across groups, and its C cluster (≈ 345–515 ms) lies outside the N2 window: see `results_summary.md` D7. Consider a C/E-only version, split by group, with the N2 window shaded |
| `state_congruency_group_n2.png` *(extra, not in the request)* | Finding 2: PD − control difference in the congruency effect per state, N2 window (C: +2.46 pp, by group, N = 136) | No committed script found; original `1115 bohyeon/state_prob/` | `5e42983` | 1560 × 1140 | 300 | Half | 104 / 51 | ❌ | **Regenerate at print size** if used. Caption prints q = 0.013 (BH), not p_FWER = 0.004 (D6) |
| `chuong_phase3_auc.png` | Finding 3: AUC of M0–M3 and ΔAUC | `scripts/phase3_models.py`; original `results/figures/` | `1155643` | 2000 × 840 | 200 | Half | 134 / 65 | ❌ | **Regenerate at print size** |
| `chuong_p4b_eegnet.png` | Finding 3: EEGNet vs. EEG_LogReg, MoCA and diagnosis | `scripts/p4b_compare.py`; original `results/figures/` | `4c3b349` | 2700 × 919 | 200 | Half (or full: wide aspect) | 180 / 88 | ❌ | **Regenerate at print size** |
| `subject_flow.csv` | Subject flow table (149 → 135; Oddball, Timing) | Table from commit `3a1991a` (Phase 4a rows added in `b5d1d46`); original `results/tables/subject_flow.csv` | `b5d1d46` | n/a (table) | n/a | Half | n/a | n/a | **Draw as a vector flow diagram** in the poster tool (include 139 → 136 → 135; see D1) |

**Summary:** none of the six image candidates reaches 300 dpi at poster size, so all need regenerating at print size (or as vector PDF/SVG) from the same saved results. Nothing has been regenerated yet.
