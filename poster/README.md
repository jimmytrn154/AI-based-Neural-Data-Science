# Poster materials

Everything for the final poster in one place. Every number is read from files in the repo (see `results_summary.md`). The only analyses added for the poster are the K-validation checks the professor asked for on Dec 5 (template separation, subset stability; `results_summary.md` → K validation). Figures are made by `scripts/poster_figures.py` (see `figures/INDEX.md`).

| File | What it is |
|---|---|
| `README.md` | Deadlines, requirements, checklist, proposed layout |
| `content_plan.md` | **Decided content (Dec 7):** sections, figures, numbers, portrait layout with height budget, owner and reviewer per section, timeline |
| `results_summary.md` | Every number the poster may use, with source file and commit; **K validation** (K selection, template separation, subset stability); **Discrepancies** section at the end |
| `novelty.md` | Contributions, one-sentence version, limitations, future work; references to cite (TODO) |
| `talk_script.md` | Script of the 3-minute verbal introduction (Mon Dec 7) |
| `figures/` | Print-size figures in `figures/print/` (seven, incl. `fig_subset_stability`), superseded screen copies, and `figures/INDEX.md` |

## Deadlines and requirements

| Date | What | Details |
|---|---|---|
| **Mon Dec 7** | 3-minute verbal research introduction | No slides. Peer feedback. Script in `talk_script.md` |
| **Wed Dec 9, 23:59** | Poster PDF by email to the TA | **A0 portrait (841 × 1189 mm)**, file name **`team#_poster.pdf`** (replace # with our team number) |
| **Mon Dec 14** | Final poster session | Bring the printed poster |

## Checklist

| # | Step | Task | Owner | Done |
|---|---|---|---|---|
| 1 | Content | Title and one-line research question | Minseo | [ ] |
| 2 | Content | Dataset & methods text (cohort, tasks, preprocessing, K = 5 shared templates, statistics) | Seonwoo | [ ] |
| 3 | Content | Finding 1 text: E across tasks (numbers from `results_summary.md`, Finding 1) | Chuong | [ ] |
| 4 | Content | Finding 2 text: conflict-related C suppression (N2) | Bohyeon | [ ] |
| 5 | Content | Finding 3 text: prediction null + EEGNet positive control | Seonwoo | [ ] |
| 6 | Content | Conclusion, Contributions, Limitations, Future work (from `novelty.md`) | Minseo | [ ] |
| 7 | Content | References (Minseo's list; see `novelty.md`) | Minseo | [ ] |
| 8 | Content | Resolve every item in `results_summary.md` → Discrepancies (all but D12 resolved Dec 5) | Bohyeon (D12) | [ ] |
| 9 | Figures | Choose final figures from `figures/INDEX.md`: decided Dec 7 in `content_plan.md` (`fig_subset_stability` is now the main K panel; `fig_model_comparison` replaces `fig_prediction`; subject flow and pooled time course to Q&A) | Chuong | [x] |
| 10 | Figures | Regenerate figures at print size: done Dec 5, `scripts/poster_figures.py` → `figures/print/` (vector PDF/SVG + 300-dpi PNG) | TBD | [x] |
| 11 | Figures | Subject-flow diagram: `figures/print/fig_subject_flow` | TBD | [x] |
| 12 | Figures | Pipeline schematic (Rest + Simon → shared K = 5 templates → back-fit to Oddball, Timing) | Seonwoo | [ ] |
| 12b | Content | Professor's feedback (Dec 5): K = 5 vs K = 4 answered with template separation and subset stability (`results_summary.md` → K validation; `PROGRESS.md` → Professor feedback (Dec 5)); decided Dec 7: its own section (3) with `fig_subset_stability` and the K = 4–7 metric table (`content_plan.md`) | Chuong | [ ] |
| 13 | Review | Every number on the poster checked against `results_summary.md` | Section reviewers; Chuong | [ ] |
| 14 | Review | Wording check: association vs. prediction; "cross-task consistency", not "external validation"; K = 4 is descriptive | Minseo | [ ] |
| 15 | Review | Full team read-through; readable from ~1.5 m (body text ≥ 24 pt, titles ≥ 72 pt) | All | [ ] |
| 16 | Export | PDF at A0 portrait 841 × 1189 mm, fonts embedded, images ≥ 300 dpi; check at 100% zoom | Chuong | [ ] |
| 17 | Export | File named `team#_poster.pdf` (with our team number) | Chuong | [ ] |
| 18 | Send | Email PDF to the TA by **Wed Dec 9, 23:59** | Chuong | [ ] |
| 19 | Send | Print for Mon Dec 14 | Chuong | [ ] |

## Proposed layout (A0 portrait, top to bottom)

> **Superseded Dec 7** by the layout in `content_plan.md` (adds the K-selection section, uses `fig_model_comparison`, drops `fig_subject_flow` and the pooled time course). Kept below for reference.

```
+-----------------------------------------------------------+
| TITLE + research question                  (names, logos) |
+-----------------------------------------------------------+
| DATASET & METHODS                                         |
|  pipeline schematic        |                              |
|  fig_subject_flow (149->135)| fig_templates_K5              |
+-----------------------------------------------------------+
| FINDING 1: E across tasks                                 |
|  fig_E_across_tasks (full width)                          |
+-----------------------------------------------------------+
| FINDING 2: conflict-related C suppression (N2, 200-350 ms)|
|  fig_conflict_N2_by_group  | fig_conflict_timecourse_pooled|
+-----------------------------------------------------------+
| FINDING 3: prediction null + EEGNet positive control      |
|  fig_prediction (half)     | (text: conclusion of F3)     |
+-----------------------------------------------------------+
| Conclusion | Contributions | Limitations | Future work    |
| References                                                |
+-----------------------------------------------------------+
```

Panel widths assumed in `figures/INDEX.md`: half width ≈ 38 cm, full width ≈ 78 cm.
