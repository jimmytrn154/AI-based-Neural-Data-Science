# Poster materials

Everything for the final poster in one place. Every number is read from files in the repo (see `results_summary.md`). The only analyses added for the poster are the K-validation checks the professor asked for on Dec 5 (template separation, subset stability; `results_summary.md` → K validation). Figures are made by `scripts/poster_figures.py` (see `figures/INDEX.md`).

| File | What it is |
|---|---|
| `README.md` | Deadlines, requirements, checklist, proposed layout |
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
| 1 | Content | Title and one-line research question | TBD | [ ] |
| 2 | Content | Dataset & methods text (cohort, tasks, preprocessing, K = 5 shared templates, statistics) | TBD | [ ] |
| 3 | Content | Finding 1 text: E across tasks (numbers from `results_summary.md`, Finding 1) | TBD | [ ] |
| 4 | Content | Finding 2 text: conflict-related C suppression (N2) | TBD | [ ] |
| 5 | Content | Finding 3 text: prediction null + EEGNet positive control | TBD | [ ] |
| 6 | Content | Conclusion, Contributions, Limitations, Future work (from `novelty.md`) | TBD | [ ] |
| 7 | Content | References (Minseo's list; see `novelty.md`) | TBD | [ ] |
| 8 | Content | Resolve every item in `results_summary.md` → Discrepancies (all but D12 resolved Dec 5) | TBD | [ ] |
| 9 | Figures | Choose final figures from `figures/INDEX.md` (`fig_subset_stability` is a supplementary / Q&A panel) | TBD | [ ] |
| 10 | Figures | Regenerate figures at print size: done Dec 5, `scripts/poster_figures.py` → `figures/print/` (vector PDF/SVG + 300-dpi PNG) | TBD | [x] |
| 11 | Figures | Subject-flow diagram: `figures/print/fig_subject_flow` | TBD | [x] |
| 12 | Figures | Pipeline schematic (Rest + Simon → shared K = 5 templates → back-fit to Oddball, Timing) | TBD | [ ] |
| 12b | Content | Professor's feedback (Dec 5): K = 5 vs K = 4 answered with template separation and subset stability (`results_summary.md` → K validation; `PROGRESS.md` → Professor feedback (Dec 5)); decide whether one sentence or the subset-stability panel goes on the poster | TBD | [ ] |
| 13 | Review | Every number on the poster checked against `results_summary.md` | TBD | [ ] |
| 14 | Review | Wording check: association vs. prediction; "cross-task consistency", not "external validation"; K = 4 is descriptive | TBD | [ ] |
| 15 | Review | Full team read-through; readable from ~1.5 m (body text ≥ 24 pt, titles ≥ 72 pt) | TBD | [ ] |
| 16 | Export | PDF at A0 portrait 841 × 1189 mm, fonts embedded, images ≥ 300 dpi; check at 100% zoom | TBD | [ ] |
| 17 | Export | File named `team#_poster.pdf` (with our team number) | TBD | [ ] |
| 18 | Send | Email PDF to the TA by **Wed Dec 9, 23:59** | TBD | [ ] |
| 19 | Send | Print for Mon Dec 14 | TBD | [ ] |

## Proposed layout (A0 portrait, top to bottom)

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
