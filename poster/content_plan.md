# Poster content plan (decided Dec 7)

What goes on the A0 portrait poster, in what order, with which figure and which numbers. Every number below is from `results_summary.md`; check it there before it goes on the poster.

## Why this selection

The course judges **scientific/engineering merit: novel findings, technical advances, unique results and insights** (Lecture 01, "Team evaluation"), in a course on **AI methods** for neural data (unsupervised learning, supervised learning, deep learning). The poster should therefore read as one AI pipeline with an honest answer at each step:

1. **Unsupervised learning** finds the brain states, and we show the number of states (K) is justified. → *K-selection panel*
2. **Statistical inference** shows what those states reveal about PD. → *Findings 1 and 2*
3. **Supervised and deep learning** test whether this is useful for predicting cognition. → *Prediction panel*

One-sentence message (top of poster, and the closing line of the talk):
> EEG brain-state dynamics differ robustly between Parkinson's patients and controls, across rest and three tasks, but they track the disease, not cognitive impairment: no model, from logistic regression to a CNN or a pretrained EEG transformer, beats age, sex and diagnosis.

## Layout (A0 portrait: 84.1 cm wide × 118.9 cm tall, long edge vertical), with height budget

Sketch drawn to rough scale (1 line ≈ 3.3 cm of height; 50 characters ≈ 84 cm of width).

```
<------------------- 84.1 cm wide ------------------>
+--------------------------------------------------+  ^
| TITLE + one-line message                         |  |
| names · team # · logos                   ~10 cm  |  |
+------------------------+-------------------------+  |
| 1 BACKGROUND &         | 2 DATA & PIPELINE       |  |
|   QUESTION             |   schematic with the    |  |
|   3-4 bullets          |   K = 5 maps (A-E)      |  |
|                        |   one-line flow ~15 cm  |  |
+------------------------+-------------------------+  |
| 3 UNSUPERVISED: HOW MANY STATES?                 |  |
|                                                  |  |
|   fig_subset_stability            | K = 4-7      |  |
|   (K = 4 4th map | K = 5 D, E)    | metric table |  |
|                                   | + Zanesco E  |  |
|                                          ~24 cm  |  |
+--------------------------------------------------+  |
| 4 FINDING 1: E across tasks, PD lower E          |  118.9 cm
|                                                  |  tall
|   fig_E_across_tasks (full width)                |  |
|                                                  |  |
|                                          ~24 cm  |  |
+------------------------+-------------------------+  |
| 5 FINDING 2:           | 6 PREDICTION:           |  |
|   conflict C (N2)      |   association ≠         |  |
|                        |   prediction            |  |
|   fig_conflict_N2_     |                         |  |
|   by_group             |   [M3 - M2 callout]     |  |
|                        |                         |  |
|                        |   fig_model_comparison  |  |
|   robustness table     |   (MoCA | PD vs ctrl)   |  |
|                        |                         |  |
|                ~36 cm  |                 ~36 cm  |  |
+------------------------+-------------------------+  |
| 7 CONCLUSION | LIMITATIONS | FUTURE | REFERENCES |  |
|                                           ~9 cm  |  |
+--------------------------------------------------+  v
```
Heights add up along the 118.9 cm edge: 10 + 15 + 24 + 24 + 36 + 9 ≈ 118 cm. Full-width figures are 78 cm wide (3 cm margins), half-width 38 cm. If it runs over, shrink section 4 first, then the robustness table.

## Owners (proposed Dec 7; to confirm with the team)

Each section has one owner, who writes the text and places the figure, and one reviewer, who checks every number against `results_summary.md`. Owners follow who built or reviewed the underlying work (`docs/TEAM_TASKS.md`).

| Section | Owner | Reviewer | Why this owner |
|---|---|---|---|
| Title + one-line message | Minseo | All | Owns the novelty statement (P2.6, `novelty.md`) |
| 1 Background & question | Minseo | Chuong | Literature check (P2.6) |
| 2 Data & pipeline (schematic, one-line flow) | Seonwoo | Chuong | Worked on epochs and trial sequences (P2.3); Chuong checks that the pipeline is drawn correctly |
| 3 Unsupervised: K selection | Chuong | Bohyeon | Built the templates and ran K-val.1/K-val.2; Bohyeon wrote the original Nov 22 separation code |
| 4 Finding 1: E across tasks | Bohyeon | Minseo | Ran P4a; Bohyeon was the P4a statistics reviewer |
| 5 Finding 2: conflict C (N2) + robustness table | Bohyeon | Seonwoo | Owns P2.4 and the robustness slide; Seonwoo made the conflict time courses (P2.3, P2.8) |
| 6 Prediction | Chuong | Minseo | EEGNet reviewer and interpretation (P4b); Minseo did the Phase 3 design review and interpretation |
| 7 Conclusion, limitations, future work | Minseo | All | `novelty.md` text |
| 7 References | Minseo | Chuong | Only checked references; includes checking "Anjum et al., 2024" |
| Layout, assembly, final number check, export, email to TA | Chuong | All (read-through) | Owns `poster_figures.py` and `results_summary.md` |

Timeline (poster due Wed Dec 9, 23:59):

| When | What |
|---|---|
| Tue Dec 8, 18:00 | Section texts and the pipeline schematic delivered to Chuong (owner), each already checked by its reviewer |
| Tue Dec 8, 18:00 | Bohyeon: either a committed, reproducible group × window interaction (D12) or it stays off the poster |
| Wed Dec 9, 12:00 | Chuong: assembled draft PDF shared |
| Wed Dec 9, 18:00 | Full-team read-through done (checklist items 13–15) |
| Wed Dec 9, before 23:59 | Chuong: export `team#_poster.pdf` and email it to the TA |

## Section contents

### Title
Working title: **"Brain-state dynamics in Parkinson's disease track the disease, not cognition: EEG microstates across rest and three tasks"**. Research question underneath: *Do differences in brain-state dynamics between rest and task carry information about cognitive function in PD, beyond resting EEG and behavior?*

### 1 Background & question
- PD often brings cognitive decline; cheap markers to track it are lacking. EEG is cheap.
- Microstates: the scalp field switches among a few quasi-stable topographies (~100 ms each), a compact description of large-scale brain-state dynamics.
- Gap: microstates in PD have not been studied (to our knowledge) across rest and several tasks with one shared template set, nor tested for predictive value.

### 2 Data & pipeline (new schematic needed: checklist item 12)
- Public cohort (OpenNeuro, CC0): 100 PD / 49 controls; 64-ch EEG; eyes-open Rest, Simon, Oddball, Interval Timing; MoCA.
- Flow as one line of text instead of the 43 cm `fig_subject_flow`: **149 → 139 (Rest + Simon, QC) → 136 (conflict) → 135 (prediction; 57 with MoCA < 26)**; Oddball 142, Timing 136.
- Schematic: Rest + Simon → GFP peaks → modified k-means (group level) → **5 shared maps (A–E)** (use the map row from `fig_templates_K5`) → back-fit to all four tasks → features (coverage, conflict ΔC) → statistics / ML.

### 3 Unsupervised learning: how many states? (requested component)
Purpose: answer the professor's K = 4 vs K = 5 question honestly. Note for wording: this is **cluster validity + resampling stability**, not a hypothesis test, so it should not be called a "statistical test" on the poster.

Message: *Cluster indices favour K = 4, but K = 4 is not reproducible: which map becomes its 4th state depends on the sample and the data source. K = 5 recovers the same five maps in every subset from n = 90.*

Content:
- Small table, K = 4–7: silhouette 0.642 / 0.500 / 0.403 / 0.366; GEV 54.8 / 56.8 / 58.4 / 59.3 % (`k_selection.csv`). State plainly that silhouette ranks K = 4 first.
- Figure: **`fig_subset_stability`** (both panels).
  - Left: at K = 4 the 4th map is E-like for shared maps from n = 90, but **D-like for Rest-only and Simon-only maps at full n**. So K = 4 either drops D (C absorbs it, |r| 0.83–0.88) or drops E.
  - Right: at K = 5, D and E are recovered (median |r| ≥ 0.99, 100% of subsets with |r| ≥ 0.9) from n = 90.
- Two supporting lines:
  - E is not an artefact of our data: it matches the published K = 5 E of Zanesco 2020 (|r| = 0.868; next best 0.431).
  - E matters: with E removed (A–D only), the PD effect moves into D and some results weaken (ablation). It is reported in the robustness table.
- Not on the poster (Q&A handout): PCA/UMAP/t-SNE embeddings (`template_analysis/figures/`). They are in-sample and E has the lowest state silhouette (0.213), so a single embedding would invite over-reading.

### 4 Finding 1: state E across tasks
Figure: `fig_E_across_tasks`. Text:
- E coverage is **higher than at Rest in all three tasks**: Simon +1.80, Oddball +2.73, Timing +1.73 pp (q ≤ 0.049).
- PD show **lower E in every task**: −4.03, −6.16, −3.73 pp (q ≤ 0.035); and **more B** (Simon +3.83, Oddball +3.10; same direction in Timing, q 0.054).
- Holds descriptively with K = 4 (Central map). Wording: "cross-task consistency", not "external validation".

### 5 Finding 2: conflict-related C suppression (N2, 200–350 ms)
Figure: `fig_conflict_N2_by_group` (drop the pooled time course; Q&A only). Text:
- Controls show lower C occupancy on incongruent trials (−1.96 pp); PD do not (+0.44 pp).
- PD − control **+2.46 pp, p_FWER = 0.004** (Freedman–Lane, age + sex, max-statistic over 6 tests). Report only this p.
- The most novel result: prior PD conflict-EEG work is spectral (theta), and this is temporally specific.

Robustness table (one row each, "holds / partly"), under the figure:

| Check | Result |
|---|---|
| Permutation inference (Freedman–Lane, max-T) | N2 ΔC holds (p_FWER 0.004) |
| Without state E (A–D templates) | N2 ΔC holds (+2.43 pp, p_FWER 0.0024); PD effect moves to D |
| Blink-cleaned / blink-excluded | E increase, PD lower E and N2 ΔC hold; C decrease weakens |
| Alpha + aperiodic adjustment (P2.8) | N2 ΔC (q 0.0068) and Rest E (q 0.0081) hold |
| K = 4 | Finding 1 same direction |

### 6 Prediction: association ≠ prediction (requested component)
Two parts:
- **Callout box (pre-specified primary test):** nested logistic models M0 (age, sex, group) → M1 (+ behavior) → M2 (+ Rest microstates) → M3 (+ task microstates); repeated 5-fold CV × 20. AUC 0.723 → 0.719 → 0.707 → 0.696. **ΔAUC M3 − M2 = −0.011 [−0.051, +0.028]**: task microstates add nothing.
- **Figure: `fig_model_comparison`** (EEG-only models, MoCA vs. PD diagnosis):
  - MoCA < 26: EEG_LogReg 0.520, EEGNet 0.524, LaBraM 0.586, all at chance and below M0 0.708.
  - PD vs. control (positive control): EEG_LogReg 0.697, EEGNet 0.734, LaBraM 0.712, all above age + sex (0.618).
  - Spectral and LaBraM drawn hollow and labelled exploratory. EEGNet vs. EEG_LogReg: Δ +0.004 [−0.130, +0.135] (MoCA).
- Takeaway line: *the pipeline and models work (they detect PD); the signal for cognition is not there at N = 135.*

Using `fig_model_comparison` plus a callout instead of the full `fig_prediction` saves ~25 cm of height. If space allows, use `fig_prediction` instead.

### 7 Conclusion / limitations / future work / references
- **Conclusion (3 bullets):** (1) shared 5-state templates are stable and match normative maps; (2) PD differ consistently (less E, more B) and in conflict timing (no N2 C suppression); (3) none of four EEG representations predicts cognitive impairment beyond demographics and diagnosis.
- **Limitations:** Rest–task order not documented (time-in-session effects possible); PD on medication; MoCA < 26 is a screen; N = 135; EEGNet single 5-fold repeat.
- **Future work:** fine-tuned foundation models; pooled cohorts; continuous MoCA.
- **References:** dataset, microstate method, Zanesco 2020, EEGNet, LaBraM, MoCA cut-off (Minseo's list; only checked references).

## Left out on purpose (Q&A / handout only)
- P2.2 probability dependence, P2.3 C↔E transitions (null), P2.5 behavior links, recovery pilot: they support the story but are not needed to make it.
- Pooled conflict time course: its clusters lie outside the N2 window and would need explaining.
- Group × window interaction (p_perm 0.0007): **not committed** (D12), so it stays off until it is.
- Template embeddings (PCA/UMAP/t-SNE), K = 6–7 details.
- `fig_subject_flow` as a figure (replaced by the one-line flow).

## Open items before Dec 9
- [ ] Pipeline schematic (section 2) does not exist yet.
- [ ] Metric table for section 3 (from `k_selection.csv`).
- [ ] References list (Minseo).
- [ ] Team number for `team#_poster.pdf`.
- [ ] `talk_script.md` cites "Anjum et al., 2024": check that reference before it goes on the poster.
