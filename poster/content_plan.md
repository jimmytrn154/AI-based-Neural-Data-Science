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
| TITLE + one-line message · names · team #  ~8 cm |  |
+------------------------+-------------------------+  |
| 1 BACKGROUND &         | 2 DATA & PIPELINE       |  |
|   QUESTION 3 bullets   |   schematic, 1-line flow|  |
|                ~13 cm  |                 ~13 cm  |  |
+------------------------+-------------------------+  |
| 3 UNSUPERVISED: HOW MANY STATES?                 |  |
| 3a fig_K_progression   | 3b embeddings, stacked  |  |
|  15 subj K4: A B C D   |  K = 4: PCA UMAP t-SNE  |  |
|     |  (E missing)     |   C (+ D), Central = E  |  |
|  138 K4: A B C Central |  K = 5: PCA UMAP t-SNE  |  |
|     |  (D merged in C) |   C and D separate      |  |
|  139 K5: A B C D E     |                         |  |
|                        |  caption (in-sample)    |  |
|- - - - - - - - - - - - - - - - - - - - - - - - - |  |
| 3c fig_subset_stability (scaled)  | 3 bullets:   |  |
|    K = 4 4th map | K = 5 D, E     | why K = 5    |  |
|                                          ~42 cm  |  |
+--------------------------------------------------+  118.9 cm
| 4 FINDING 1: E across tasks, PD lower E          |  tall
|   fig_E_across_tasks (full width, redrawn        |  |
|   ~20 cm tall)                           ~20 cm  |  |
+------------------------+-------------------------+  |
| 5 FINDING 2:           | 6 PREDICTION:           |  |
|   conflict C (N2)      |   [M3 - M2 callout]     |  |
|   fig_conflict_N2_     |                         |  |
|   by_group             |   fig_model_comparison  |  |
|                        |   (MoCA | PD vs ctrl)   |  |
|   robustness table     |                         |  |
|   (3 rows)     ~30 cm  |                 ~30 cm  |  |
+------------------------+-------------------------+  |
| 7 CONCLUSION | LIMITATIONS | FUTURE | REFS ~6 cm |  |
+--------------------------------------------------+  v
```
Heights add up along the 118.9 cm edge: 8 + 13 + 42 + 20 + 30 + 6 ≈ 119 cm. Full-width figures are 78 cm wide (3 cm margins), half-width 38 cm. Section 3 grew from 24 to 42 cm (Dec 8: map progression and embeddings added), so the other sections were tightened: title 10 → 8, sections 1-2 15 → 13, Finding 1 24 → 20 (section height, incl. header and text; the figure itself is 78 × 14 cm, see `canva_plan.md`), sections 5-6 36 → 30 (robustness table cut to 3 rows), bottom 9 → 6.

If it still runs over, cut in this order: (1) the K = 5 recovery panel of `fig_subset_stability` (keep the K = 4 panel; the progression figure already shows K = 5 recovering D and E); (2) the K = 4-7 metric table becomes one sentence; (3) the robustness table moves to the handout.

## Owners (proposed Dec 7; to confirm with the team)

Each section has one owner, who writes the text and places the figure, and one reviewer, who checks every number against `results_summary.md`. Owners follow who built or reviewed the underlying work (`docs/TEAM_TASKS.md`).

| Section | Owner | Reviewer | Why this owner |
|---|---|---|---|
| Title + one-line message | Minseo | All | Owns the novelty statement (P2.6, `novelty.md`) |
| 1 Background & question | Minseo | Chuong | Literature check (P2.6) |
| 2 Data & pipeline (schematic, one-line flow) | Seonwoo | Chuong | Worked on epochs and trial sequences (P2.3); Chuong checks that the pipeline is drawn correctly |
| 3 Unsupervised: K selection | Chuong | Bohyeon | Built the templates and ran K-val.1/K-val.2; Bohyeon wrote the original Nov 22 separation code |
| 4 Finding 1: E across tasks | Bohyeon | Minseo | P4a statistics reviewer; the A1–A6 storyline is the source of "PD higher B" |
| 5 Finding 2: conflict C (N2) + robustness table | Bohyeon | Seonwoo | Owns P2.4 and the robustness slide; Seonwoo made the conflict time courses (P2.3, P2.8) |
| 6 Prediction | Chuong | Minseo | Wrote and ran Phase 3, EEGNet (P4b) and the exploratory spectral / LaBraM runs; Minseo did the Phase 3 design review and interpretation |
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

Message: *With 4 states, two different brain states are forced to share a map, and which two depends on the sample: at 15 subjects E is missing, while in the full cohort D is merged into C. Only K = 5 keeps C, D and E apart, and it recovers the same five maps in every subset from n = 90. Cluster indices favour K = 4, but K = 4 would merge C, the state that carries the N2 conflict effect (Finding 2), with D.*

The section reads left to right, top to bottom: **3a** what happened (maps), **3b** what it looks like in map space (embeddings), **3c** proof that it is not a one-off (resampling).

**3a: map progression, 15 subjects → full cohort K = 4 → K = 5** (new figure `fig_K_progression`, 38 × 18 cm; section 3 sizes trimmed Dec 8 so 3a/3b and 3c do not overlap in Canva)
- Three rows of scalp maps, columns aligned so that each state sits under its counterpart (A, B, C, D/Central, E), polarity aligned to K = 5 (map polarity is arbitrary):
  1. **Draft K = 4, 15 subjects** (10 PD / 5 control; `templates_K4_draft.fif`): A, B, C, **D**, and **no E** (draft D vs K5 E |r| = 0.278).
  2. **Full-cohort K = 4, 138 subjects** (`templates_K4.fif`): A, B, C, **Central**. **D is merged into C** (K4 C vs K5 D |r| = 0.882); Central is E (vs K5 E 0.986).
  3. **K = 5, 139 subjects** (`templates_K5.fif`): A, B, C, **D**, **E**. Both split states are back (draft D vs K5 D 0.988; K4 Central vs K5 E 0.986).
- Each map is captioned with its |r| to the K = 5 map of its column (no arrows; Dec 8). Row titles give N only: the draft's 53.7% subject-mean GEV needs the raw recordings and was not recomputed (`results_summary.md`).
- Make it from the three `.fif` files; the current `results/figures/chuong_templates_K4_draft.png`, `chuong_templates_K4.png` and `chuong_templates_K5.png` are screen-size, have unaligned polarity (C is flipped between K4 and K5) and can only be used as a mock-up.

**3b: embeddings of the per-subject maps, K = 4 above K = 5** (Dec 8, Chuong's choice: the layout of the original `template_analysis/figures/template_K4_embedding.png` and `template_K5_embedding.png`, stacked; slot 38 × 16 cm)
- Two rows (K = 4 on top, K = 5 below) × three projections (PCA, UMAP, t-SNE). What to see: at K = 4 the C cluster is the largest (241 maps) because it contains D; at K = 5 C and D are separate clusters.
- The originals can only be a mock-up: their text is about 12 pt at this size, and their colours contradict the poster (K = 5 E red, D tan, C purple; K = 4 Central, which is E, in the tan K = 5 uses for D). The final version is redrawn in `scripts/poster_figures.py` with the same layout, the poster's state colours (K = 4 Central in E's purple, K = 4 C in C's green, labelled "C (+ D)") and ≥ 22 pt text. `fig_K_embedding_stacked` was made (Dec 8), but the Canva poster keeps the original `template_K4_embedding.png` / `template_K5_embedding.png` images in the 3b slot; the PCA-only `fig_K_embedding` was deleted.
- Caption must say: in-sample (these are the maps the clustering was fit on), illustration only; UMAP and t-SNE distances are not meaningful; E has the lowest state silhouette (0.213).
- The K = 4–7 metric table is dropped to make room (cut-order item 2). Its point goes into the "Why K = 5" box: silhouette ranks K = 4 first (0.642 vs 0.500 at K = 5).

**3c: subset stability** (`fig_subset_stability`, regenerated at 55 × 16 cm), with 3 bullets beside it:
- Left panel: at K = 4 the 4th map changes with the sample: D-like in 4 of 10 15-subject subsets (so the draft was not a fluke), E-like for shared maps from n = 90, and **D-like for Rest-only and Simon-only maps at full n**. K = 4 always drops either D (C absorbs it, |r| 0.83–0.88) or E.
- Right panel: at K = 5, D and E are recovered (median |r| ≥ 0.99, 100% of subsets with |r| ≥ 0.9) from n = 90.
- Supporting lines: E matches the published K = 5 E of Zanesco 2020 (|r| = 0.868; next best 0.431); with E removed (A–D only) the PD effect moves into D (robustness table).

**Numbers check.** `scripts/poster_figures.py` refuses numbers that are not in `results_summary.md`. Before the two new figures can be drawn, add to `results_summary.md` → K validation: the draft fit (15 subjects, 10 PD / 5 control, GEV 53.7%) and draft-vs-K4/K5 template |r| (only draft D vs K5 D/E is there now), recomputed from the `.fif` files, not copied from `PROGRESS.md`.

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

| Check | N2 ΔC result |
|---|---|
| Without state E (A–D maps) | holds (+2.43 pp, p_FWER 0.0024) |
| Blink: 9 Simon recordings excluded | holds (+2.47 pp, q 0.010) |
| Alpha + aperiodic adjusted | holds (+2.70 pp, q 0.0068) |

Sources and caveats in `results_summary.md` → "Robustness of N2 ΔC" (Dec 8). The alpha row runs on 111 people, and N2 ΔC is not significant in 2 of P2.8's 6 alternative specifications: say so if asked.

(Cut to 3 rows on Dec 8 for space. The permutation row is already in the Finding 2 text, and "K = 4: Finding 1 same direction" goes into the Finding 1 text.)

### 6 Prediction: association ≠ prediction (requested component)
Two parts:
- **Callout box (pre-specified primary test):** nested logistic models M0 (age, sex, group) → M1 (+ behavior) → M2 (+ Rest microstates) → M3 (+ task microstates); repeated 5-fold CV × 20. AUC 0.723 → 0.719 → 0.707 → 0.696. **ΔAUC M3 − M2 = −0.011 [−0.051, +0.028]**: task microstates add nothing.
- **Figure: `fig_model_comparison_v2`** (updated Dec 9; replaces `fig_model_comparison` in the same 38 × 18.5 cm slot). Matched inputs (62 channels), evaluation v2 folds, repeat 1; `results_summary.md` → "Model comparison (matched inputs, v2)".
  - Top row: the two pre-specified models side by side (filled): EEG_LogReg (Rest + Simon) and EEGNet (Simon). Below: exploratory models (hollow): microstates Rest / Simon, EEGNet Rest, LaBraM Rest / Simon, Spectral (n = 110), Cz delta (Singh 2023).
  - MoCA < 26: EEG_LogReg 0.520, EEGNet 0.597, LaBraM 0.586 / 0.570; all below M0 0.708. **No EEG model adds to M0** (baseline + EEG minus baseline, Δ −0.100 to +0.003; no CI above 0).
  - PD vs. control (positive control): EEG_LogReg 0.687, EEGNet 0.806, LaBraM Simon 0.749; age + sex 0.562 on the PD-stratified folds. Added to age + sex: EEG_LogReg +0.167 [+0.052, +0.288], EEGNet +0.271 [+0.169, +0.376] (stacked, mildly optimistic), LaBraM Simon +0.238.
  - Pre-specified head-to-head, EEGNet − EEG_LogReg: MoCA +0.078 [−0.054, +0.207], PD +0.119 [−0.005, +0.234]: not distinguishable (replaces the v1 +0.004).
  - If asked: for PD, Simon beats Rest (microstates +0.136 [+0.015, +0.254], EEGNet +0.228 [+0.098, +0.353]); LaBraM shows no difference.
- Takeaway line: *the models work (they detect PD, mainly from the Simon task); EEG adds nothing to demographics and diagnosis for cognition at N = 135.*

Using `fig_model_comparison_v2` plus a callout instead of the full `fig_prediction` saves ~25 cm of height. `fig_prediction` still draws the v1 values; do not use it without redrawing. The full grid (Rest / Simon / Rest + Simon × model, incremental Δ panel) is `fig_model_comparison_matched` (78 × 44 cm, handout / Q&A).

### 7 Conclusion / limitations / future work / references
- **Conclusion (3 bullets):** (1) shared 5-state templates are stable and match normative maps; (2) PD differ consistently (less E, more B) and in conflict timing (no N2 C suppression); (3) none of five EEG representations, from Rest or Simon, adds to demographics and diagnosis for cognitive impairment (MoCA < 26), while the same models detect PD.
- **Limitations:** Rest–task order not documented (time-in-session effects possible); PD on medication; MoCA < 26 is a screen; N = 135; EEGNet single 5-fold repeat, and its incremental value is stacked on its own out-of-fold outputs (mildly optimistic); EEGNet trained poorly on 4-s Rest windows; all models beyond EEG_LogReg and EEGNet Simon are exploratory.
- **Future work:** fine-tuned foundation models; pooled cohorts; continuous MoCA.
- **References:** dataset, microstate method, Zanesco 2020, EEGNet, LaBraM, MoCA cut-off (Minseo's list; only checked references).

## Left out on purpose (Q&A / handout only)
- P2.2 probability dependence, P2.3 C↔E transitions (null), P2.5 behavior links, recovery pilot: they support the story but are not needed to make it.
- Pooled conflict time course: its clusters lie outside the N2 window and would need explaining.
- Group × window interaction (p_perm 0.0007): **not committed** (D12), so it stays off until it is.
- K = 6–7 details; the K = 4–7 metric table (one sentence in the "Why K = 5" box instead).
- `fig_subject_flow` as a figure (replaced by the one-line flow).

## Open items before Dec 9
- [x] Pipeline schematic (section 2): built in Canva as six boxes with arrows (Seonwoo to review).
- [x] Redraw the stacked K = 4 / K = 5 embeddings (PCA, UMAP, t-SNE) at 38 × 16 cm in the poster style. **Done Dec 8:** `fig_K_embedding_stacked` (replaces `fig_K_embedding`, deleted).
- [x] Chuong: add the draft-template numbers to `results_summary.md` (section 3, "Numbers check"), then make `fig_K_progression` (3a) and `fig_K_embedding` (3b) in `scripts/poster_figures.py`, in the print style (Okabe-Ito state colours, ≥ 22 pt text, vector + 300 dpi) and with the number check. **Done Dec 8** (`scripts/poster_figures.py`; all ten figures pass the number check).
- [x] Regenerate the existing figures at the sizes in `canva_plan.md` §3 (final sizes fitted to the built Canva skeleton, Dec 8: `fig_K_progression` 38 × 18, `fig_K_embedding` 38 × 12, `fig_subset_stability` 55 × 16, `fig_E_across_tasks` 78 × 14, `fig_conflict_N2_by_group` 38 × 14, `fig_model_comparison` 38 × 18.5). **Done Dec 8** (`scripts/poster_figures.py`; all ten figures pass the number check).
- [x] References list (Minseo): on the poster at 24 px (team decision).
- [x] Team number: UG5 (`UG5_poster.pdf`).
- [ ] `talk_script.md` cites "Anjum et al., 2024": check that reference before it goes on the poster.
