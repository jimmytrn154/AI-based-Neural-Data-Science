# Project Progress Tracker

BME54701 team project: brain-state differences between rest and task in Parkinson's disease (wording changed Dec 5: the recording order is not documented; see `README.md` → Order of recordings).
See `README.md` for the plan and `docs/proposal.tex` for the full proposal.

**Status key:** ⬜ not started · 🟨 in progress · ✅ done · 🟥 blocked · ⏸️ postponed

**How to use this file:**

- Teammates read this file on GitHub; Chuong updates it from what teammates send (see `docs/TEAM_TASKS.md`, Handoff rules).
- Add one line to the daily log each day someone works on the project.
- Record every change to a shared rule (exclusion, filters, K, features) in the decision log, with the date and who agreed.

---

## Phase overview

| Phase | Window | Status | Notes |
|---|---|---|---|
| 1. Data structure (unsupervised) | Oct 20 → Oct 26 | ✅ | Progress presentation held (per team; the deck is not in the repo) |
| 2. Consolidation | Oct 27 → Dec 1 | 🟨 | Phase 2 results presented Nov 9; plan revised Nov 15; most tasks delivered and verified by Dec 1; remaining items decided in the Phase 3–4 plan |
| 3. Prediction | Dec 1 → Dec 5 | ✅ | Done Dec 2 (`4c3b349`): primary ΔAUC M3 − M2 −0.011 [−0.051, +0.028], no added value. K5 only (no K4 models). Teammate review not recorded |
| 4. Extensions (core now required) | Dec 1 → Dec 5 | ✅ | Done Dec 2: 4a Oddball / Timing generalization (`b5d1d46`, K4 side by side `0305172`); 4b EEGNet vs logistic (`21ac843`, `4c3b349`). 4a condition level not done. Teammate reviews not recorded |
| Final presentation and poster | Dec 7 → Dec 14, 2026 | 🟨 | Dec 7: 3-minute verbal introduction (no slides); Dec 9: poster PDF to the TA; Dec 14: poster session. Materials in `poster/` (Dec 5) |

---

## Phase 1: data structure (Oct 20 → Oct 26)

**Goal:** preliminary unsupervised results showing how microstates vary between rest and the Simon task, and between congruent and incongruent conditions. The presentation opens with the research questions.

### Milestones

| Date | Milestone | Owner | Status |
|---|---|---|---|
| Oct 20 | Shared rules and interfaces agreed; repo and `config.yaml` set up | All | ✅ |
| Oct 21 | **Draft templates released** (~15 subjects, K = 4) | Chuong | ✅ |
| Oct 22 | **Final templates released** (full cohort, K chosen) | Chuong | ✅ (Oct 23; primary K = 5) |
| Oct 23 | Task-level metrics delivered for Rest and Simon | Chuong | ✅ |
| Oct 24 | All feature tables merged; PD/MoCA associations run; figures chosen | All | ✅ (teammates' outputs committed in their own folders: `seonwoo_S1-S6_review/`, `bohyeon_adjusted/`; not moved into `results/`) |
| Oct 25 | Slides finished and rehearsed | All | ✅ (per team; the deck is not in the repo) |
| Oct 26 | **Progress presentation** | All | ✅ (per team) |

### 0. Setup (all)

| Task | Owner | Due | Status | Notes |
|---|---|---|---|---|
| Create shared repo with the agreed layout (`src/`, `notebooks/`, `results/`, `docs/`) | Chuong | Oct 20 | ✅ | |
| Write `config.yaml` (DATA_ROOT, exclusion rules, filters, K, random seed) | Chuong | Oct 20 | ✅ | |
| Everyone installs the environment (mne, pycrostates, h5py, pandas, statsmodels, scikit-learn, umap-learn) and loads one subject | All | Oct 20 | 🟨 | Chuong ✅ (`.venv`, `requirements.txt`) |
| Fix and write down the exclusion rule **before looking at results** | All | Oct 20 | ✅ | >6 interpolated channels; `trials_simon == exclude` |
| Agree on file formats: templates, label sequences, feature CSVs keyed by `subject_id` | All | Oct 20 | ✅ | |
| Agree on the statistics template (tests, covariates, FDR) | All | Oct 20 | ✅ | |

### 1. Behavior and sanity checks (Chuong; reassigned from Minseo, Oct 23)

| Task | Owner | Due | Status | Notes |
|---|---|---|---|---|
| Reproduce Simon RT, correct trials (514.7 / 557.4 ms) | Chuong | Oct 23 | ✅ | 514.4 / 557.4 ms (141 subjects; per-subject means first) |
| Reproduce Simon error rates (6.4% / 14.8%) | Chuong | Oct 23 | ✅ | 6.44% / 14.82% with errors / all trials (the Guide's definition); `behavior.csv` spec uses errors / responded trials: 6.84% / 16.27% |
| Simon effect by group (RT and errors) | Chuong | Oct 23 | ✅ | Descriptive: RT effect PD +47 / C +35 ms (Guide +50 / +34); incongruent errors PD 18.0% / C 8.5% (Guide 17.6 / 8.4). `docs/behavior_sanity_checks.md` |
| Behavioral feature table (`results/features/behavior.csv`) | Chuong | Oct 23 | ✅ | 141 rows, 14 columns: primary error rates (errors / responded trials) plus Guide-definition `_all` columns and responded counts (Oct 24); rules in config `behavior` |

### 2. Templates and task-level dynamics (Chuong)

| Task | Owner | Due | Status | Notes |
|---|---|---|---|---|
| Shared loading and preprocessing functions (1–40 Hz, 250 Hz, exclusion) | Chuong | Oct 21 | ✅ | `src/io.py`, `src/preprocess.py`; n: Rest 149, Simon 141, both 141 |
| GFP-peak extraction, with equal peaks per subject and task | Chuong | Oct 21 | ✅ | `ms.subject_peaks`; outliers > mean + 3 SD of peak GFP dropped per recording |
| Draft templates (~15 subjects, K = 4) | Chuong | Oct 21 | ✅ | Unblocks Seonwoo, Minseo, Bohyeon. Refit Oct 22 at 2–20 Hz with sub-P048 replaced by sub-P009: 10 PD + 5 C; template GEV 53.7% ± 9.0% (group level 75.5%); labels A–D **provisional**; `results/figures/chuong_templates_K4_draft.png` |
| Final group templates (fit K = 4–7; report K = 4 and 5) | Chuong | Oct 22 | ✅ | **Primary K = 5** (team decision Oct 23; rule gave K = 4). 139 subjects after QC; template GEV K4 54.8%, K5 56.8%, K6 58.4%, K7 59.3%. K = 5 labels A–E visually confirmed (A–D r ≥ 0.97 with draft; E = central maximum with opposite-sign temporal edges). K = 4 kept as sensitivity with 4th map 'Central' (C includes canonical D); K = 6, 7 sensitivity only. **Dec 5 K validation** (`poster/results_summary.md` → K validation): in-sample silhouette K4 0.409 / K5 0.343 (`template_analysis/`, `245f2d2`); subset stability (`e154ef4`): the K = 4 4th map is D-like in 40% of 15-subject subsets (hence the draft's D) and E/Central-like in every shared subset from n = 90; K = 5 recovers D and E (\|r\| ≥ 0.9) in every shared subset from n = 90. `results/figures/chuong_templates_K{4..7}.png` |
| Task-specific templates and spatial-correlation check | Chuong | Oct 22 | ✅ | K = 5: Rest-only vs shared \|r\| A .99, B .99, C .99, D 1.00, E .98; Simon-only A 1.00, B .99, C 1.00, D 1.00, E .98. (K = 4 sensitivity: Rest-only lacked the 'Central' map, r = .39) |
| Back-fitting function shared in `src/microstates.py` | Chuong | Oct 21 | ✅ | `ms.load_templates(4, cfg)`, `ms.backfit(inst, templates, cfg)`; epochs via `pio.epochs_to_mne` |
| Rest and Simon metrics: duration, occurrence, coverage, GEV, transitions | Chuong | Oct 23 | ✅ | **Primary now K = 5**: `results/features/microstates_task.csv` (149 subjects; Rest 148, Simon 140 recordings after K = 5 QC); sensitivity files `_nosmooth`, `_qcincluded`, `_K4` (with 'Central'), `microstates_rest_noblink.csv` (113) |

### 3. Condition-level dynamics (Seonwoo)

| Task | Owner | Due | Status | Notes |
|---|---|---|---|---|
| Load Simon cue-locked epochs; drop bad epochs; keep correct trials | Seonwoo | Oct 21 | ✅ | Config trial rules (correct, RT 150–1500 ms, no bad epochs, ≥ 40 per condition): 138 subjects. Committed in `seonwoo_S1-S6_review/` (reviewed Nov 2; not moved into `results/`). |
| Reproduce the Simon ERP at Cz (Dataset Guide, Figure 2) | Seonwoo | Oct 21 | ✅ | `seonwoo_erp_cz.png`: central positivity ≈ 440 ms, larger for incongruent; matches the Guide (138 subjects) |
| Topographic segmentation of each condition's ERP (0–800 ms) | Seonwoo | Oct 22 | ✅ | Template-based: condition ERPs labeled with the shared K = 5 templates (137 subjects); `seonwoo_erp_segmentation.png` |
| Single-trial back-fitting and state-probability time courses | Seonwoo | Oct 23 | ✅ | 137 subjects (Simon recording QC applied); 2–20 Hz, 250 Hz, K = 5, documented smoothing |
| Congruent vs. incongruent: cluster-based permutation test | Seonwoo | Oct 24 | ✅ | 5,000 permutations, family-wise corrected over states and times: E incongruent > congruent 464–576 ms (+1.6 points, p = 0.008); C incongruent < congruent 348–512 ms (−1.2 points, p = 0.006); `seonwoo_conflict_timecourse.png` |
| Conflict-effect feature in 200–350 ms and 400–750 ms windows | Seonwoo | Oct 24 | ✅ | `conflict.csv` (137 rows; per-state incongruent − congruent differences, 10 columns), reproduced exactly from S4. Definition of the scalar conflict effect still to agree (see Blockers) |

### 4. Comparisons, networks and clustering (Bohyeon)

| Task | Owner | Due | Status | Notes |
|---|---|---|---|---|
| Statistics functions on dummy data (mixed models, partial Spearman, FDR) | Bohyeon | Oct 21 | ✅ | `src/stats.py` (committed in `bohyeon/` and `bohyeon_adjusted/`; the Nov 7 version adds a fallback optimizer for the mixed model; not yet moved into `src/`): FDR by family, paired Wilcoxon + rank-biserial, mixed model, partial Spearman with bootstrap CI, group model |
| Rest vs. Simon within-subject comparisons | Bohyeon | Oct 23 | ✅ | `rq1_stats.csv` (139 subjects): Simon > Rest for A and E coverage and occurrence; Simon < Rest for C coverage and C duration (FDR-significant). Mixed models added Nov 7 (`rq1_mixed.csv`, reproduced): no task × group interaction; group term shows less E at rest in PD (secondary, see Blockers) |
| Reorganization index (Jensen–Shannon divergence) and coverage change | Bohyeon | Oct 23 | ✅ | `reorganization.csv` (139 subjects), reproduced: JSD = mean over the five source states of the Rest-vs-Simon Jensen–Shannon divergence (log 2) of transition probabilities |
| Transition networks (rest vs. Simon) | Bohyeon | Oct 24 | ✅ | `bohyeon_transition_networks.png`: 2 strongest outgoing edges per state (same at Rest and in Simon); rule to be stated on the figure |
| Subject embedding (PCA, UMAP) and k-means clustering; alignment with group and MoCA | Bohyeon | Oct 24 | ✅ | Rerun Nov 7 with state E: k = 2 (searched 2–10), silhouette 0.21 (weak); no alignment with group (ARI 0.001) or MoCA |
| PD vs. control and MoCA associations for all primary features | Bohyeon | Oct 24 | ✅ | Rerun Nov 7 (`rq3_stats.csv`): one RQ3 family of 108 tests, mean durations and Mann–Whitney added, sub-P001 restored; nothing survives FDR (smallest adjusted p = 0.10). Small follow-up: keep all valid Rest recordings in the `rest_meandur_*` tests |

### 5. Recovery pilot (Chuong; reassigned from Minseo and Bohyeon, Oct 23; exploratory)

| Task | Owner | Due | Status | Notes |
|---|---|---|---|---|
| Define the recovery measure and baseline window (response-locked epochs) | Chuong | Oct 24 | ✅ | Baseline cue −200–0 ms; Euclidean distance of state probabilities from baseline; mean over +200–1000 ms after keypress (`docs/recovery_pilot.md`) |
| Incongruent vs. congruent and error vs. correct recovery (per `docs/TEAM_TASKS.md` C4) | Chuong | Oct 24 | ✅ | 140 subjects; `results/features/recovery.csv`, `results/figures/chuong_recovery.png`. Errors compared with size-matched correct subsets |
| PCA trajectories of response-locked activity (optional) | Chuong | Phase 2 | ⏸️ | Postponed to Phase 2 (Oct 24) |
| Split-half reliability (odd vs. even trials, Spearman–Brown) | Chuong | Oct 24 | ✅ | Overall recovery 0.97 (keep); conflict effect 0.24 (drop); error effect 0.68 (keep, marginal) |

### 6. Robustness checks (owner of each analysis)

| Task | Owner | Due | Status | Notes |
|---|---|---|---|---|
| Rest results without recordings with `nICremoved == 0` | Chuong | Oct 24 | ✅ | Blink-sensitivity file `results/features/microstates_rest_noblink.csv` (113 Rest recordings; 35 of 149 have `nICremoved == 0`). RQ1 rerun on it by Bohyeon (`bohyeon 261112/results/rest_noblink/`, N = 106): E and A changes hold, C's decrease no longer FDR-significant. Remaining reruns are P2.7 |
| Key results at K = 4 and K = 5 | Each analysis owner | Oct 24 | 🟨 | RQ1 (B2–B5) rerun at K = 4 by Bohyeon (`bohyeon 261112/results/K4/`); RQ2 and RQ3 not rerun at K = 4 |

### 7. Presentation (all)

| Task | Owner | Due | Status | Notes |
|---|---|---|---|---|
| Slide outline: research questions → data → methods → results → plan | All | Oct 24 | ✅ | Presented (per team; deck not in repo) |
| Results slides, one or two per analysis | Each analysis owner | Oct 25 | ✅ | Presented (per team; deck not in repo) |
| Slide on sanity checks (reference values reproduced) | Minseo | Oct 25 | ✅ | Presented (per team); source `docs/behavior_sanity_checks.md` |
| Slide on next phases | Chuong | Oct 25 | ✅ | Draft `docs/slides_chuong.md`; presented (per team) |
| Rehearsal and timing check | All | Oct 25 | ✅ | Per team |

### 8. Presentation support (Minseo, from Oct 24; see `docs/TEAM_TASKS.md`)

| Task | Owner | Due | Status | Notes |
|---|---|---|---|---|
| M1: install the environment and load one subject | Minseo | Oct 24 | ⬜ | Not confirmed in the repo |
| M2: sanity-check slide (same as section 7 row) | Minseo | Oct 25 | ⬜ | From `docs/behavior_sanity_checks.md` |
| M3: fill the Phase 1 results summary table below | Minseo | Oct 25 | ⬜ | Table below is still empty (checked Nov 15) |
| M4: assemble the slide deck (style, A–E terminology, numbers match the files) | Minseo | Oct 25 | ⬜ | |
| M5: draft questions for the professor (below) | Minseo | Oct 25 | ⬜ | Section below is still empty (checked Nov 15) |

### Phase 1 results summary

*Fill in as results arrive. Keep it to one or two lines each.*

| Question | Result | Figure | Confidence |
|---|---|---|---|
| Sanity checks reproduced? | | | |
| Chosen K and explained variance | | | |
| Rest vs. Simon templates similar? | | | |
| RQ1: rest vs. Simon dynamics | | | |
| RQ2: congruent vs. incongruent | | | |
| RQ3: PD vs. control, MoCA, errors | | | |
| Recovery measurable? | | | |
| Subject clusters vs. clinical groups | | | |

### Questions to bring to the professor on Oct 26

-
-

### Professor's feedback (Oct 26)

*Record the feedback here right after the presentation. It drives the Phase 2 plan.*

-
-

---

## Phase 2: consolidation

**Goal:** test whether the Phase 1 picture (Simon shifts the brain-state balance from C towards E, and conflict trials do so more) is real, specific to E, and robust, then interpret it. Phase 2 scope narrowed to validating and explaining the C-down / E-up pattern (rest -> Simon and congruent -> incongruent); the main research question is unchanged.

**Research question structure:**

- **Main question** (answered in Phase 3): Do differences in brain-state dynamics between rest and task carry information about cognitive function in PD, beyond resting EEG and behavioral tests?
- **Sub-questions RQ1–RQ3** (done in Phase 1): rest vs. Simon dynamics; congruent vs. incongruent; groups and cognition.
- **Current focus** (Phase 2): is the C-down / E-up pattern real and robust, what is E, what does it mean, and is it new?

### Professor's feedback on the Phase 2 presentation (Nov 9)

1. **E vs. normative templates.** Compare state E with published normative microstate templates, with proper controls and baselines.
2. **Probability dependence.** State probabilities sum to 1: is the E increase more than the compositional consequence of the C decrease?
3. **C↔E transitions.** Look at the transitions between C and E directly, in the conflict windows.
4. **Randomization tests.** Use permutation or surrogate tests rather than relying only on parametric p-values.
5. **Brain activity.** What does the C → E pattern say about brain activity?
6. **Novelty.** What is new compared with other papers?

### Done so far (Nov 9 deck)

| Item | Owner | Status | Evidence |
|---|---|---|---|
| Phase 2 scope narrowed to validating and explaining the C-down / E-up pattern (rest -> Simon and congruent -> incongruent); the main research question is unchanged. | All | ✅ | Nov 9 deck (not in repo) |
| E internal validation: spatial distinctness (K5 E–C \|r\| = 0.337; C–D 0.796 for comparison), recurrence across K (K4 Central–K5 E 0.986, K5 E–K6 F 0.960, K6 F–K7 G 0.948) and across tasks (Rest-only E vs. Simon-only E 0.948; vs. shared E 0.984 / 0.983) | Chuong (templates) | ✅ | Recomputed Nov 15 from `results/templates/` |
| Coverage sensitivity: Simon − Rest coverage A +2.20, C −3.00, E +1.80 points (N = 139); E +1.45 without smoothing, +1.76 with QC-excluded recordings (N = 141); K = 4 and no-blink runs also done | Bohyeon | ✅ | `bohyeon 261112/results/{task,nosmooth,task_qcincluded,K4,rest_noblink}/rq1_stats_*.csv` |
| **P2-B7** conflict state contrast (N = 137): D = Δ(E) − Δ(C) is +1.23 points in theta (FDR p = 0.00724), +0.67 in N2 (0.214); PD − control in D: N2 −2.80 points (FDR p = 0.0291, **not age/sex adjusted**), theta −0.86 (0.349) | Bohyeon | ✅ | `bohyeon 261112/results/task/B7_conflict_state_contrast.csv` |
| **P2-B8** conflict group windows (N = 136, age/sex adjusted): PD − control N2 Δ(C) +2.46 points (FDR p = 0.00513), D −2.90 (0.0413); theta Δ(E) −1.35 (0.0443); group × window for C p = 0.00203 | Bohyeon | ✅ | `bohyeon 261112/results/task/b8_adjusted_tests_task.csv` |
| Normative-template comparison (P2.1): our E vs. 12 published template sets (MS-Template-Explorer), centred Pearson \|r\| on common channels; best matches Zanesco 2020 E (0.868) and Zanesco 2021a E (0.843) | Minseo | ✅ verified Nov 15 | Code and README in `P2_1/`; reproduced from the original template files (`results/features/p2_1_normative_*.csv`) |

**Limitations of the work so far:**
- E partly splits across two maps at K = 7 (\|r\| = 0.82 with F, 0.83 with G); at K = 4–6 it has one clear counterpart.
- P2-B7's group difference in D is **unadjusted** (no age/sex); P2-B8 holds the adjusted version (N2 D −2.90 points, FDR p = 0.041).
- **Task order and recording times are unavailable** (checked Dec 1: MNE `meas_date` is empty, `EEG.etc` has no times, no `*_scans.tsv` or `.vmrk` files locally, and the BrainVision `bvtime` stamps were truncated to their low 32 bits). Rest–task differences may therefore include time-in-session effects (fatigue, practice, electrode drift) that cannot be separated from task effects. **Dec 5 follow-up (original OpenNeuro metadata):** the original file numbers have a fixed last digit per task (Rest 1, Simon 3, Oddball 4, Timing 5), and the behavior-file timestamps show Simon before Oddball on the same day in all 144 people with both (median 19 min). Rest has no timestamp, so the Rest–task order is still unverified. The research question now says "between rest and task" (`README.md` → Order of recordings).

All numbers above were checked against the outputs on Nov 15 (`bohyeon 261112/README.md`). The P2-B7 and P2-B8 samples differ by sub-P069 (sex recorded "F\|M", dropped from the sex-adjusted P2-B8 models).

### Revised plan (Nov 15)

| ID | Item | Feedback | Owner | Status | What remains |
|---|---|---|---|---|---|
| P2.1 | E vs. normative templates | 1 | Minseo | 🟨 in progress (verified Nov 15) | Done (`P2_1/`, verified): full 5 × K matrices for all 12 sets; A–D controls (A, B match the same letter in 12/12 sets, C 11, D 10; \|r\| 0.83–0.99); within-set baseline between different classes (median 0.42–0.77, max 0.68–0.88); E's best match is the set's E-type map in 3 of 12 sets (Zanesco 2020 0.868, Zanesco 2021a 0.843 with runner-up F 0.775, Hwang 2025 0.513), and C in the six 4-class sets without E; Custo 2017 (A–G) included: our E matches their D (0.72), their E 0.08; Rest-only and Simon-only E give the same matches; common-channel correlation equals re-referencing to the common subset; interpolation diagnostic only. Remaining: Koenig 2024 meta-maps (not among the 12); native electrode coordinates; uncertainty (bootstrap over subjects' maps); account for eyes-closed vs. our eyes-open/task data |
| P2.2 | Probability dependence: is E-up more than the compositional consequence of C-down? | 2 | Chuong | ✅ done (Nov 18) | Part 1 (Nov 17): E's share of non-C time rises and E rises in log-ratio terms, so E-up is more than a proportional redistribution of C's time. Part 2 (Nov 18): the fit to E rises on a non-competitive measure (mean \|r\|, q 0.012), and E samples are not more C-like in Simon, so E-up is not mainly relabelled C frames; small effects, not significant at GFP peaks. See the P2.2 notes below |
| P2.3 | C↔E transitions | 3 | Seonwoo | ✅ delivered Nov 18, verified Dec 1 | No C↔E incongruent − congruent difference survives correction (FWER p 0.060–0.90; see the P2.3 review note). Also delivered the per-trial sequences for P2.4. Plan: | C → E and E → C in the N2 and theta windows, incongruent vs. congruent; observed vs. expected given occurrences; directional asymmetry; where E segments come from |
| P2.4 | Randomization / surrogate tests | 4 | Bohyeon | 🟨 delivered Nov 30, all steps verified Dec 1; interaction permutation delivered in `P2_4_updated/` (p_perm 0.0007) but not committed: its sign-flip rows don't reproduce (Dec 5, `poster/results_summary.md` D12) | Result (see the P2.4 review note): N2 Δ(C) PD − control survives Freedman–Lane with max-statistic correction (p_FWER 0.004); N2 D and theta Δ(E) do not. Plan: | Group-label permutation for the P2-B7 / P2-B8 group results, Freedman–Lane for the age/sex-adjusted models and a max-statistic correction across the six P2-B8 group tests; within-subject sign-flip for condition contrasts; segment-shuffle or Markov surrogates for transitions; all on **one fixed sample** |
| P2.5 | Brain-activity interpretation | 5 | Minseo, with Seonwoo | 🟨 Seonwoo's support part delivered and verified Dec 1; Minseo's analysis and the error-trial EEG comparison outstanding | Δ(E) does not predict error rate (p 0.63); E–RT link in congruent trials may be a keypress-timing effect (see the P2.5 review note). Plan: | Trial level: correct vs. error incongruent trials, and reaction time; subject level: E increase vs. Simon error rate; then a cautious interpretation using P2.1–P2.3 |
| P2.6 | Novelty: what is new? | 6 | Minseo (pending confirmation) | 🟨 contribution text agreed Dec 5 (`poster/novelty.md`); literature check and reference list not delivered | Targeted literature check: microstates in PD (rest and task); microstates in conflict tasks (Simon, Stroop, flanker); rest-to-task microstate changes; extra classes in clinical groups. Then a "contribution" statement, with claims at the level the evidence supports |
| P2.7 | Blink sensitivity | — | Chuong | ✅ done (Nov 17) | See the P2.7 notes below. RQ1 coverage: E holds in both checks; C's decrease weakens (FDR p 0.128 without the 33, 0.072 after cleaning). Group results with blink-cleaned Rest: all hold (PD less E at rest, coverage −4.07, FDR q 0.010; RQ3 still nothing significant). P2-B7 holds; P2-B8 keeps N2 Δ(C) and the C interaction, while three borderline results (q 0.041–0.044) move to q 0.059–0.069 with 9 fewer subjects and unchanged estimates |
| P2.8 | Alpha control: spectral parameterization of Rest | — | Seonwoo | ✅ delivered Nov 18, verified Dec 1 | Main results survive alpha / aperiodic adjustment (N2 Δ(C) q 0.0068, Rest E q 0.0081) but not every specification (see the P2.8 review note). Plan: | Periodic (alpha peak) and aperiodic Rest features; test whether the main results survive them |
| P2.9 | Recovery pilot: report the go/no-go result | — | Chuong | 🟨 slide drafted (Nov 18) | Result exists (`docs/recovery_pilot.md`: keep overall recovery and error effect, drop the conflict effect); it was not in the Nov 9 deck. Slide drafted in `docs/slides_chuong_final.md` (slide 3, with P2.2 part 1 and P2.7 slides); to add to the shared deck |

**P2.7 note (Nov 15, from Bohyeon's outputs; report only).** Simon − Rest coverage change: mean [95% bootstrap CI], rank-biserial r, Cohen's d_z, FDR p (RQ1 family of 20 tests):

| State | Primary run, N = 139 | No-blink run, N = 106 | Primary data, same 106 subjects |
|---|---|---|---|
| A | +2.20 [+0.75, +3.67], r 0.29, d_z 0.26, p 0.012 | +2.12 [+0.50, +3.71], r 0.29, d_z 0.25, p 0.038 | identical to the no-blink run |
| C | −3.00 [−5.20, −0.58], r −0.26, d_z −0.21, p 0.025 | −2.41 [−5.03, +0.36], r −0.22, d_z −0.17, p 0.128 | identical to the no-blink run |
| E | +1.80 [+0.72, +2.92], r 0.40, d_z 0.27, p 0.0005 | +1.58 [+0.27, +2.78], r 0.34, d_z 0.24, p 0.019 | identical to the no-blink run |

The no-blink file holds the same per-subject values as the primary file, so the no-blink run equals the primary analysis restricted to those 106 subjects. In the 33 subjects it drops (Rest recordings with `nICremoved == 0`), mean changes are A +2.46, C −4.88, E +2.52 points. Recomputed with Bohyeon's `stats.py` and procedure, which reproduces her primary results exactly.

**P2.7 blink follow-up (Nov 15).**

*Who are the 33?* (Rest recordings with no eye component removed, vs. the other 106 of the 139.) No difference in group (PD/control 25/8 vs. 67/39, Fisher p = 0.21), sex (F/M 15/17 vs. 36/70, p = 0.21; F|M excluded), age (median 68 vs. 70, Mann–Whitney p = 0.74) or MoCA (26 vs. 26, p = 0.31). Rest C coverage is higher (median 33.1% vs. 22.0%, p = 0.0002) and Rest E coverage lower (5.9% vs. 11.8%, p = 0.001); Rest A does not differ (22.0% vs. 21.9%, p = 0.77).

*Cleaning* (rule fixed in config `phase2.blink_cleaning` before any coverage result: 0.5-s windows with Fp1/Fp2 peak-to-peak > 100 µV in the 2–20 Hz data marked BAD_blink and excluded from back-fitting; `notebooks/chuong_blink_clean.py`, `results/features/microstates_rest_blinkclean.csv`). Applied to all 35 QC-passing Rest recordings without eye-component removal; 20 had time marked (median 0.7%, IQR 0–10.7%, max 42%), 19 of them among the 33. Unmarked recordings reproduce their primary values exactly. After cleaning, the 33 still have higher Rest C (median 31.8% vs. 22.0%, p = 0.008), and their mean C change is −1.77 points (−4.88 before cleaning).

Simon − Rest coverage, all 139 subjects (same format as the table above):

| State | Primary | Blink-cleaned Rest |
|---|---|---|
| A | +2.20 [+0.75, +3.67], r 0.29, d_z 0.26, p 0.012 | +1.95 [+0.47, +3.42], r 0.26, d_z 0.22, p 0.040 |
| C | −3.00 [−5.20, −0.58], r −0.26, d_z −0.21, p 0.025 | −2.26 [−4.56, +0.13], r −0.21, d_z −0.16, p 0.072 |
| E | +1.80 [+0.72, +2.92], r 0.40, d_z 0.27, p 0.0005 | +1.67 [+0.59, +2.81], r 0.37, d_z 0.25, p 0.0017 |

Limitation: the 2–20 Hz band attenuates slow blink waveforms, so the 100 µV rule marks time in only 19 of the 33 recordings; residual blink activity below the threshold is not removed.

**P2.7 remaining reruns (Nov 17; rules fixed beforehand in config `phase2.blink_sensitivity_reruns`).** Bohyeon's scripts unchanged; the primary reruns reproduce her committed results (largest difference 1e-13; the RQ1 mixed models converge with lbfgs here instead of powell, CI within 1.4e-4). Code `notebooks/chuong_p2_7_reruns.py`; table `results/features/p2_7_blink_sensitivity.csv`. A result holds if its sign and its side of FDR q = 0.05 are unchanged.

| Results | Check | Tests | Hold | FDR q < 0.05, primary → check |
|---|---|---|---|---|
| RQ1 mixed models, group and task × group terms | Blink-cleaned Rest | 40 | 39 | 2 → 2 |
| RQ3 (B6) group models and partial correlations, incl. reorganization | Blink-cleaned Rest | 108 | 106 | 0 → 0 |
| P2-B7 | Without the 9 Simon recordings with no eye component removed (N 137 → 128) | 6 | 6 | 2 → 2 |
| P2-B8 | Same (N 136 → 127) | 21 | 18 | 7 → 4 |

- **The three "fails" in RQ1/RQ3 are sign flips of null estimates** (p 0.82–0.98), not changes in conclusions.
- **PD has less E at rest** (RQ1 mixed model): coverage −3.96 → −4.07 points (q 0.012 → 0.010), occurrence −0.34 → −0.35 per s (q 0.003 → 0.002).
- **P2-B7:** theta D = Δ(E) − Δ(C) +1.23 → +1.13 points (q 0.007 → 0.019); N2 PD − control in D −2.80 → −2.82 (q 0.029 → 0.043).
- **P2-B8 holds:** N2 Δ(C) PD − control +2.46 → +2.47 points (q 0.005 → 0.010); group × window for C (q 0.002 → 0.004); controls' N2 Δ(C) and theta Δ(E) vs. zero.
- **P2-B8 no longer below 0.05:** N2 D PD − control −2.90 → −2.92 (q 0.041 → 0.062); theta Δ(E) PD − control −1.35 → −1.28 (q 0.044 → 0.069); controls' N2 D vs. zero (q 0.041 → 0.059). The estimates barely change, so this reflects fewer subjects (9 removed, 4 of them controls) rather than blink artifacts. These three were already borderline.

**P2.2 part 1 (Nov 17; definitions fixed beforehand in config `phase2.probability_dependence`).** `notebooks/chuong_p2_2_probability_dependence.py`, `results/features/p2_2_probability_dependence.csv`, `results/figures/chuong_p2_2_probability_dependence.png`. N = 139, Simon − Rest; mean [95% bootstrap CI], rank-biserial r, FDR q (one family of 12):

| Measure | A | B | C | D | E |
|---|---|---|---|---|---|
| Coverage change, observed (points) | +2.20 | −0.80 | −3.00 | −0.21 | +1.80 |
| Expected if C's lost time is shared in proportion to Rest coverage | +0.84 | +0.70 | — | +0.85 | +0.61 |
| Excess, observed − expected | +1.36 [+0.23, +2.42] | −1.50 [−2.59, −0.50] | — | −1.06 [−2.30, +0.19] | +1.19 [+0.10, +2.33] |
| Share of non-C time, X / (100 − C) | +1.64 [+0.16, +3.20], r 0.19, q 0.083 | −2.17 [−3.68, −0.75], r −0.24, q 0.028 | — | −1.30 [−2.90, +0.41], r −0.06, q 0.56 | **+1.83 [+0.35, +3.35], r 0.32, q 0.0035** |
| CLR (log units) | +0.05, q 0.14 | −0.08, q 0.037 | −0.16, q 0.0035 | +0.02, q 0.90 | **+0.18 [+0.10, +0.26], r 0.40, q 0.0003** |

log(E/X): E/A +0.13 (q 0.11), E/B +0.26 (r 0.39, q 0.0003), E/D +0.16 (r 0.26, q 0.018).

- **E-up is not just C-down redistributed:** a proportional share-out of C's time would raise E by about 0.6 points; it rises by 1.8, so about two-thirds is excess. E's share of non-C time rises (q 0.0035), E has the largest CLR increase of the five states, and E rises relative to B and D (not significantly relative to A, which also rises).
- **The rest of the reorganization:** B loses share (q 0.028) and A gains (q 0.083, not significant); D is flat.
- **Blink-cleaned Rest (sensitivity):** same conclusions: E share +1.80 (q 0.0048), CLR E +0.17 (q 0.0005), log E/B and E/D q ≤ 0.015; CLR C −0.13 (q 0.014).
- **Limit:** these are coverage (composition) results. Back-fitting assigns each sample to one state, so they cannot show whether frames lost by C are relabelled E; that is part 2 (spatial correlation over time, second-best labels).

**P2.2 part 2 (Nov 18; definitions fixed beforehand in config `phase2.probability_dependence_part2`).** `notebooks/chuong_p2_2_part2.py`, `results/features/p2_2_part2_probability_dependence.csv`, per-subject measures `results/features/p2_2_part2_subject_measures.csv` (no demographics), `results/figures/chuong_p2_2_part2.png`. N = 139, Simon − Rest; mean [95% bootstrap CI], rank-biserial r, FDR q (one family of 7). The correlations reproduce pycrostates' assignments exactly (checked on sub-C001).

| Measure | Rest | Simon | Change | r | q |
|---|---|---|---|---|---|
| Mean \|r\| with E (all labelled samples) | 0.285 | 0.292 | **+0.007 [+0.001, +0.012]** | 0.26 | 0.012 |
| Mean \|r\| with C | 0.461 | 0.445 | −0.016 [−0.026, −0.005] | −0.28 | 0.012 |
| Mean \|r\| with B / D / A | | | −0.010 / −0.012 / +0.000 | | 0.012 / 0.018 / 0.90 |
| E samples whose runner-up is C | 28.8% | 28.1% | −0.7 points [−1.3, −0.1] | −0.21 | 0.035 |
| C samples whose runner-up is E | 15.4% | 16.3% | **+1.0 points [+0.3, +1.6]** | 0.30 | 0.012 |

- **E rises on a non-competitive measure:** each sample counts for every template, so this is not forced by C-down. The fit to E rises while the fit to B, C and D falls. Effects are small (|r| changes below 0.02).
- **No sign that E's new frames are borderline C frames:** in Simon, E samples have C as runner-up slightly *less* often. C samples do have E as runner-up more often, but so do all states (runner-up E share, Simon − Rest: A +0.5, B +0.9, C +1.0, D +1.1 points; descriptive). E-like activity rises in the signal generally, not specifically at C's expense.
- **GFP peaks only (sensitivity):** B, C and D fall (p ≤ 0.0005); E +0.003, p 0.16 (not significant). The E increase is carried by samples away from the GFP peaks, so it is weaker where the maps are most stable.
- **Blink-cleaned Rest:** same conclusions (E +0.006, q 0.028; C −0.013, q 0.041; E → runner-up C q 0.043; C → runner-up E q 0.035).
- **Conclusion for P2.2:** E-up is more than C-down redistributed (part 1) and is not mainly C frames being relabelled E (part 2). Caveat: small effects, and not significant at GFP peaks.

**Review of Bohyeon's P2.4 delivery (`P2_4_bohyeon/`; received and reviewed Nov 30 by Chuong).** Code (3 scripts in `src/`, which import her verified B7/B8/`stats.py` from `bohyeon 261112/src`), 4 result tables, 9 figures; no README. Two per-subject tables hold group, age and sex (`p2_4_fixed_subjects.csv`, `p2_4_transition_surrogate.csv`) and are git-ignored. Fixed sample: the sex-complete 136 (89 PD, 47 control; sub-P069 out), as `phase2.group_sample`.

*Verification (Chuong, in a scratch copy of her pipeline with the repo's `conflict.csv` and `subjects.csv`):* step 1 (fixed sample, B7/B8 rerun) reproduces her files exactly (largest difference 9e-14) and reproduces the committed B8 results (1e-15); step 2 (permutations, 10,000, seed 42) reproduces her table within 1e-15. Her own "reproducible with seed: False" flag is a floating-point artefact (exact-equality check; batched statistics differ by 3e-16). Step 5 (transition surrogates) needed Seonwoo's P2.3 files; with them (Dec 1) it reproduces her table within 9e-16 and agrees with Seonwoo's independent implementation (see the P2.3 review note).

| P2.4 test | Result |
|---|---|
| Group differences, Freedman–Lane permutation (age, sex), max-statistic over the six P2-B8 group tests | **N2 Δ(C) PD − control survives** (+2.46 points, p_perm 0.0006, p_FWER 0.004). N2 D (p_FWER 0.054) and theta Δ(E) (0.087) do not; their unadjusted permutation p (0.013, 0.019) match the parametric ones |
| Within-subject sign-flip vs. zero (PD, control: family of 12; all subjects: family of 6) | Same FDR decisions as the parametric tests. Significant: controls N2 Δ(C), N2 D, theta Δ(E); all subjects theta Δ(E) and theta D (q 0.019) |
| P2-B7 on the fixed 136 (not permuted) | N2 PD − control in D q 0.025 (0.029 on 137); theta E − C q 0.010 |
| Transition surrogates (constrained segment shuffle within trial pieces; 10,000) | Theta, both conditions: E → C more and C → E less often than chance (all subjects, z −10 to +12, q 0.0002). N2 incongruent: weaker, opposite direction (C → E more, q 0.006). No PD − control difference survives FDR (q ≥ 0.098) |

- **Conclusion:** the main P2-B8 group result (N2 Δ(C)) survives permutation with family-wise correction; the other two group results do not, consistent with P2.7, where they were also the first to drop.
- **Not covered:** the group × window interaction (C, q 0.002 parametric) and the unadjusted P2-B7 group test were not permutation-tested.
- **Caveats:** sign-flip assumes symmetric contrasts; D is skewed (up to +1.59; she flags it). The segment shuffle also destroys stimulus-locked trends (P(C) and P(E) change across the window), so part of the theta E → C excess may reflect C rising late in the window rather than direct E → C dynamics; and the effect is the same in both conditions, so it is not conflict-specific.
- **To ask:** a short README; a permutation test for the C group × window interaction. (The sequences and P2.3 tables came from Seonwoo's P2.3 package.)

**Review of Seonwoo's P2.3 delivery (`P2_3_Seonwoo/`, dated Nov 18; reviewed Nov 30–Dec 1 by Chuong).** Code (`02_code/`), the per-trial sequences that P2.4 needed, result tables, four figures, bilingual reports and validation. N = 137, 43,988 correct trials; windows N2 200–348 ms and theta 400–748 ms. Null: within each trial window, the run labels are reordered in every possible way with no two equal neighbours (expected counts computed exactly). Primary measure: (observed − expected C→E or E→C) / all transitions, incongruent − congruent; sign-flip test with max-|t| correction over 4 tests (rule fixed in his `analysis_plan.json`, not in `config.yaml`).

*Verification:* his package check passes (532 files); `run_p2_3.py` rerun gives all 10 tables byte-identical; his 7 unit tests pass. **Independent check:** Bohyeon's separate implementation (P2.4 step 5, enumeration) on his sequence file reproduces every observed count exactly and every expected count within 3e-14. Sequence file: 137 subjects, all `accuracy` 1, RT 150–1000 ms, −200 to 800 ms (251 samples per trial), labels A–E and −1; no group, age or sex.

| Window | Direction | Incongruent − congruent (points) | FWER p |
|---|---|---|---|
| N2 | C → E | +0.34 [+0.06, +0.63] | 0.077 |
| N2 | E → C | −0.34 [−0.63, −0.08] | 0.060 |
| Theta | C → E | −0.06 [−0.23, +0.10] | 0.90 |
| Theta | E → C | +0.25 [+0.05, +0.46] | 0.072 |

- **Result: no C↔E condition difference survives correction.** The same holds with equal trial counts per condition and for the 14 secondary tests (outgoing probabilities, net direction, origin of E entries; N = 134). So the conflict-related C-down / E-up does not show up as more direct C → E switching. This is not evidence of no effect.
- **Caveat:** the null shuffles order within the window, so it ignores time trends: in theta, P(C) rises from 0.22 to 0.29 and P(E) falls from 0.18 to 0.13 across the window (r ±0.97 with time). This matters for the "observed vs. chance" levels (P2.4 step 5) more than for the incongruent − congruent contrast.
- **Limits:** correct trials only, so no error-trial labels for P2.5; the sequence file is 427 MB and stays out of git (`.gitignore`, as do `01_data/`, which holds dataset copies). Overlap with Bohyeon's `1115 bohyeon/transition_prob` is now settled in favour of this analysis (same question, documented method).

**Review of Seonwoo's P2.5 support delivery (`P2_5_Seonwoo/`, dated Nov 30; reviewed Dec 1 by Chuong).** Partial P2.5, as he states: support analyses for Minseo, who leads P2.5. Code, 5 aggregate tables, 6 figures, reports; no per-subject rows (committable). Inputs: his P2.3 labels and trial tables, P2.8's `subjects.csv` and `microstates_task.csv` (identical to the repo's). Rules in his `analysis_plan.json` (exploratory, not in `config.yaml`). It also refers to Minseo's own P2.5/P2.6 archive (on Drive, not delivered to the repo).

*Verification:* rerun from the P2.3 / P2.8 files in scratch: all 5 tables within 2e-12; his built-in replay of Minseo's archived numbers passes (proxy table exact, subject model within 1e-7). Trial selection matches `config.yaml` (correct, not bad, RT 150–1500 ms) for all 43,988 trials.

| Analysis | Result |
|---|---|
| Correct trials: E in a window vs. RT (within-subject, per RT doubling; BH over 6) | Congruent: theta +2.87 points (q 8e-9), late 464–576 ms +2.60 (q 0.0003). Incongruent: none survives |
| Error vs. correct incongruent RT (behavior only) | Errors 114 ms faster (137 subjects, 3,455 errors) |
| Late-window E conflict effect, PD − control (age, sex; N = 136) | −2.69 points, p 0.002, **window chosen after looking at these data** |
| Subject level: Δ(E) (Simon − Rest) vs. incongruent error rate (N = 135) | +0.09 points per point, p 0.63 (no link) |
| Response-aligned proxy (correct labels shifted by RT) | E higher on incongruent around the keypress (−100 to +100 ms: +0.85 points, q 0.027); C lower before it |
| Error vs. correct E (the core trial-level question) | **Not computed.** Only Minseo's archived estimate (−0.90 points, p 0.19, N = 135), from a private file not available to him |

- **Main point:** E's change from Rest to Simon does not predict error rate, and the error-trial EEG comparison is still missing.
- **Concern (Chuong): the E–RT link may be a timing effect.** The windows are stimulus-locked, the keypress falls inside the theta window (median RT about 500–560 ms) and E peaks at the keypress (`chuong_E_timecourse.png`). So RT can change E-in-window simply by moving the keypress, not through cognition. He notes motor and cognitive parts cannot be separated; a response-locked analysis is needed before interpreting it.
- **Error-trial EEG:** P2.3 holds correct trials only. The error labels can be produced with the repo pipeline (the recovery pilot already back-fitted response-locked error trials, `notebooks/chuong_recovery.py`), with no private file needed.
- **Samples differ across analyses** (138, 136, 135); report each with its N.

**Review of Seonwoo's P2.8 delivery (`P2_8_Seonwoo/`, dated Nov 18; reviewed Dec 1 by Chuong).** Rest spectra (Welch, 4-s windows) of 149 recordings, FOOOF 1.1.1 at 2–40 Hz on a posterior ROI (P3, Pz, P4, O1, Oz, O2); alpha peak height, aperiodic exponent and offset added as covariates to the B8 group models, the RQ1 paired and mixed models and Rest group models. Fit quality rule R² ≥ 0.90 (his choice, in `analysis_plan.json`, not `config.yaml`) removes 28 of 149, so the samples are smaller: 111 for the conflict models, 113–119 for the Rest models.

*Verification:* rerun from his PSDs in a separate environment (FOOOF installed in scratch, not in the project `.venv`): same samples and exclusions; primary results within 1e-5 (estimates) and 2e-5 (q); **no FDR decision changes in any of 1,013 tests**. Sensitivity runs differ up to 0.04 because FOOOF fits on thresholds depend on the scipy version (e.g. a 0.001-high alpha peak detected or not). **Independent check:** his PSDs recomputed from the raw Rest EEG with our loader (channels by name) for sub-C001 and sub-P040 match within 1.5e-13.

| Result (primary, adjusted for alpha height, aperiodic exponent and offset) | Estimate | BH q |
|---|---|---|
| N2 Δ(C), PD − control (N = 111) | +2.71 points | 0.0068 |
| C group × window interaction | −3.02 points | 0.0031 |
| N2 D and theta Δ(E), PD − control | | 0.054, 0.066 (already not significant in this sample before adjustment) |
| Simon − Rest E / C (N = 114) | +2.09 / −3.74 points | 0.0016 / 0.0115 |
| Rest E, PD − control (mixed model, N = 113) | −3.93 points | 0.0081 (0.077 in the same sample before adjustment) |

- **The main results survive alpha and aperiodic control:** the N2 Δ(C) group difference, the C interaction, the Rest → Simon E increase and less E at rest in PD.
- **Caveats:** N2 Δ(C) is not significant in two of six alternative specifications (all-channel average q 0.064; only Rest recordings with eye components removed q 0.056). Adjustment *strengthens* several Rest group effects (E, and D and A in the mixed model), which may reflect the covariates differing by group rather than a cleaner estimate; report baseline and adjusted side by side. The blink-cleaned check was added after he saw the primary results (he says so).
- **Not committed:** `01_data/` (subject table copy, 25 MB channel PSDs) and two per-subject tables with group, age and sex (`primary_conflict_model_input.csv`, `p2_8_exclusion_ledger.csv`).


**Review of Bohyeon's Nov 15 delivery (`1115 bohyeon/`; reviewed Nov 16 by Chuong).** Results and figures only: no code, no README. Five analyses, all congruent vs. incongruent Simon trials with PD vs. control:

| Folder | What it tests | Fits | Result | Caveat |
|---|---|---|---|---|
| `state_prob` | PD − control in incongruent − congruent coverage, 5 states × 3 windows, one FDR family of 15 | P2-B8, extended to all five states | Reproduces P2-B8's N2 Δ(C): PD − control +2.46 points (FDR p 0.013). Theta Δ(E) −1.35 points no longer survives (raw p 0.022, FDR p 0.17) | Primary FDR family for P2-B8 to be agreed (see Blockers) |
| `state_observed_runs` | PD − control in the raw count of state runs, incongruent − congruent | Not in the plan | 11 of 15 significant; PD lose more runs in every state and window | Raw counts, not normalized; consistent with PD having fewer correct incongruent trials. Likely a trial-count effect: drop, or redo as a rate |
| `transition_prob` | Incongruent − congruent transition probabilities, 20 transitions × 3 effects × 3 windows (families of 60) | Overlaps P2.3 | One survives: controls, theta, D → E (FDR p 0.040) | Not C ↔ E; P2.3 needs one owner and one method |
| `JSD_rest_reference` | Jensen–Shannon divergence of each condition's transitions from the subject's own Rest | New (links RQ1 reorganization to the conflict contrast) | No group differences; controls, theta: incongruent further from Rest than congruent (FDR p 0.030); group × condition null | Mostly null; minor supporting point at most |
| `JSD_behavior` | Incongruent-vs-congruent transition divergence vs. RT and error-rate conflict costs (partial Spearman, age and sex; FDR over 18) | P2.5, subject level | PD: ρp +0.26 to +0.34 (FDR p 0.022–0.048); controls null | **Confounded by transition count** (below) |

*Transition-count check on `JSD_behavior`* (Chuong, from Bohyeon's per-subject table; her values reproduce). Divergence from fewer transitions is larger by sampling noise, and subjects with larger conflict costs have fewer transitions (ρ with log total transitions: −0.43 to −0.62 for error cost, −0.34 to −0.44 for RT cost). Adding log total transitions as a covariate, PD:

| PD | Bohyeon's ρp | With transition count |
|---|---|---|
| Error cost, analysis window | +0.31 (p 0.003) | +0.04 (p 0.71) |
| Error cost, theta | +0.27 (p 0.010) | +0.08 (p 0.44) |
| RT cost, theta | +0.33 (p 0.002) | +0.20 (p 0.055) |
| RT cost, N2 | +0.27 (p 0.011) | +0.18 (p 0.094) |

The error-cost links disappear and the RT-cost links weaken to borderline. Not a finding yet; needs the transition count as a covariate, or a divergence measure corrected for trial count, before it goes to P2.5. Two per-subject files (`jsd_behavior_subject_values.csv`, `jsd_subject_values.csv`) hold group, age and sex and stay uncommitted.

**Dependencies:**
- P2.5 depends on P2.1–P2.3.
- Novelty claims (P2.6) only for findings that survive P2.4.
- Phase 3 starts Dec 2 (P2.2 done; P2.4 verified except the interaction permutation).

**Postponed (kept listed):** RT-sorted analysis of E; conflict adaptation; PCA trajectories (recovery pilot, C5). Phase 4 core (Oddball / Timing generalization, EEGNet) is no longer postponed: required since Dec 1.

**Timeline:** final presentation Monday Dec 7, 2026; the schedule from Dec 1 is in the Phase 3–4 plan below.

### Earlier Phase 2 placeholder items (Oct 26), for the record

- [x] Research questions after the feedback: Phase 2 scope narrowed to validating and explaining the C-down / E-up pattern (rest -> Simon and congruent -> incongruent); the main research question is unchanged.
- [ ] Robustness: K, blinks, filter choices (RQ1 at K = 4, no smoothing, QC included, no-blink; blinks done in P2.7)
- [ ] Alpha control with spectral parameterization (Rest) → P2.8
- [ ] Fix the final feature set
- [x] Go/no-go decision on the recovery analysis (Oct 23; reporting is P2.9)

## Phase 3–4 plan (agreed Dec 1: Chuong, pending team confirmation; rules in `config.yaml` → `phase3`, `phase4`, `subjects.oddball`, `subjects.intervaltiming`)

**Professor's feedback on the Phase 2 report (received by Dec 1):**
- (a) We rely too much on statistical tests: **one FDR-corrected analysis per question** is enough, with robustness checks as backup.
- (b) Generalize to the **Oddball and Interval Timing** tasks.
- (c) Include a **deep learning model** (e.g. EEGNet).

So the core of Phase 4 (generalization and deep learning) is now required. The final storyline follows a teammate's A1–A6 "overall_analysis" structure (one FDR family per analysis); P2.2, P2.4, P2.7, P2.8 and K = 4 go on **one robustness slide**. Decisions are in the decision log (Dec 1, proposed).

### Feasibility checks (Dec 1; read-only)

| Check | Result |
|---|---|
| Phase 3 sample (Rest and Simon coverage, `conflict.csv`, `behavior.csv`, sex F/M) | **135** (88 PD, 47 control). Not 136: sub-P001 is in the P2.4 sample but its Rest recording failed QC, so it has no Rest features |
| MoCA < 26 / ≥ 26 (missing) | All 57 / 78 (0 missing); PD 46 / 42; control 11 / 36 |
| K5 features for Phase 3 | All exist for all 135: `microstates_task.csv` (Rest E, Rest B, Simon E), `conflict.csv` (N2 Δ(C), theta Δ(E); committed only under `seonwoo_S1-S6_review/results/features/`), `behavior.csv` (incongruent error rate, RT effect; 0 missing) |
| K4-with-Central features | **Task-level coverage exists** (`microstates_task_K4.csv`: A, B, C, Central; Rest 147, Simon 140 recordings; 134 of the 135). **No K4 condition-level file**: N2 Δ(C) and theta Δ(Central) need computing (Simon cue epochs back-fitted with `templates_K4.fif`) |
| Teammate's A1–A6 (`src/overall_analysis`, `figures/overall_analysis/`, K4 variants) | **Not in the repo: to integrate.** The "PD: higher B" finding comes from it and is not yet verified here |
| Oddball data | 146 continuous recordings, 146 trial tables, epochs `lock-precue`, `lock-gocue`, `lock-resp` (146 each, about 100 MB per file). With Simon-like rules: **145** (97 PD, 48 control; 144 sex-complete) |
| Interval Timing data | 139 continuous recordings, 139 trial tables, epochs `lock-cue`, `lock-go`, `lock-resp` (139 each, about 106 MB per file). With Simon-like rules: **139** (94 PD, 45 control; 138 sex-complete). 134 subjects have all four tasks |
| Config rules for Oddball / Timing | **Missing**: `config.yaml` has subject rules for Rest and Simon only; `select_subjects` also expects a `trials_intervaltiming` column, but the dataset uses `trials_timing` (small code fix) |
| Compute (timed on sub-C002) | Continuous back-fit: Oddball 761 s of EEG in 1.5 s, Timing 1467 s in 2.6 s → a whole task in minutes. Epochs: Timing GO-locked (80 × 11 s) 1.5 s, Oddball pre-cue (240 × 3.5 s) 2.1 s. **The cost is coding and checking, not compute** |
| Deep learning | `torch`, `braindecode`, `tensorflow` **not installed**; PyTorch installable for this Python (3.10). No CUDA; Apple M4 Pro (20-core GPU through PyTorch's MPS backend, 14 CPU cores, 24 GB RAM). Estimate for EEGNet on Simon cue epochs (135 subjects × about 300 trials, 64 channels × 128 samples, about 1.3 GB in memory): roughly 5–15 min per fold, **0.5–1.5 h per 5-fold run** (not measured, since torch is not installed) |

### Phase 3: prediction (primary analysis = one model comparison)

- **Target: MoCA < 26 (impaired) vs ≥ 26.** Rule: use the binary target if the smaller class has at least 40 subjects, otherwise continuous MoCA. Counts: 57 impaired / 78 not (135) → binary.
- **Sample:** the 135 above (K4 sensitivity: 134).
- **Nested models, features fixed in advance** (`config.yaml` → `phase3.models`, written Dec 1 before any model was fitted):

| Model | Features | Count |
|---|---|---|
| M0 | Age, sex, group (PD / control) | 3 |
| M1 | M0 + Simon incongruent error rate, Simon RT effect | 5 |
| M2 | M1 + Rest E coverage, Rest B coverage | 7 |
| M3 | M2 + Simon − Rest E coverage change, N2 Δ(C), theta Δ(E) | 10 |

- **Method:** L2-regularized logistic regression; repeated stratified 5-fold cross-validation (20 repeats, seed 42), the **same splits for every model, saved to `results/features/phase3_folds.csv`** (subject_id → fold per repeat) before any model is fitted; scaling and the choice of C (inner 3-fold) inside the training folds only.
- **Primary result: ΔAUC of M3 vs. M2**, where each subject's out-of-fold probability is averaged over the 20 repeats; 95% CI from 2,000 bootstrap resamples of subjects (seed 42). **No other tests.** AUC and Brier of M0–M3 are reported descriptively.
- **Secondary, descriptive only:** the same models within PD (88; 46 impaired / 42 not), without group.
- **Sensitivity (no extra tests), if time (Sat):** the same models with K4-with-Central features (Central for E, K4 C for C), side by side. P3.1 is K5 only (Dec 2).
- **Optional, only if time:** calibration plot; selective prediction (risk–coverage curve).
- **PD confound handled (Dec 1):** impairment is much more common in PD (46 / 88) than in controls (11 / 47), so **group is in M0** and every EEG model must add information beyond it; the within-PD models are the descriptive check.
- **Owners:** code (P3.1 feature table, P3.2 models) Chuong; design review, interpretation, slides and the optional calibration plot Minseo.
- **P3.1 done (Dec 2):** `scripts/phase3_inputs.py` → `results/features/phase3_features.csv` (135 × target + 7 features; no group / age / sex / MoCA) and `phase3_folds.csv` (20 repeats × 5 folds of 27, 11–12 impaired per fold, seed 42). Checks pass: N = 135, 57 / 78, no missing values, each subject tested once per repeat.
- **P3.2 first run (Dec 2, K5; to review):** `scripts/phase3_models.py` → `phase3_model_comparison.csv`, `phase3_oof_predictions.csv`, `results/figures/chuong_phase3_auc.png`. AUC of repeat-averaged probabilities (mean over repeats ± SD; Brier): M0 0.723 (0.705 ± 0.020; 0.208), M1 0.719 (0.695 ± 0.025; 0.216), M2 0.707 (0.676 ± 0.028; 0.223), M3 0.696 (0.692 ± 0.023; 0.230). **Primary ΔAUC M3 − M2 = −0.011, 95% CI [−0.051, +0.028]: no added value of rest–task features.** Descriptive: M1 − M0 −0.003 [−0.052, +0.043], M2 − M1 −0.012 [−0.042, +0.012]. Within PD (88; 46 / 42): AUC 0.660, 0.640, 0.599, 0.568 (M0–M3). Inner CV chose C at or near the grid floor (median 0.001–0.003 for M2, M3; refit on all 135: C = 0.001), so models are strongly shrunk; prediction rests mainly on group and age.

### Phase 4a: generalization to Oddball and Interval Timing (core)

- Apply the **K5 templates without refitting** (and K4-with-Central as sensitivity) to the continuous Oddball and Timing recordings: same preprocessing (2–20 Hz, 250 Hz), smoothing, recording QC (template GEV robust z < −3) and metrics as Rest / Simon. Outputs `results/features/microstates_oddball.csv`, `microstates_timing.csv`.
- Questions: do the two main group findings (PD lower E, higher B) and the task shift (E up from Rest) appear in each task?
- Statistics (`phase4.generalization.tests_per_task`), **one family of 10 tests per task**: Task − Rest coverage change for A–E (sign-flip) and PD − control task coverage for A–E (OLS with age and sex, HC3), Benjamini–Hochberg over the 10; same model code as A1–A6 once integrated.
- Condition level only if time: Oddball standard vs. oddball (pre-cue locked), Timing short vs. long (GO-locked).
- Subject rules in `config.yaml` (Dec 1): `has_<task> == 1`, `trials_<task>` in ok / partial, nInterp ≤ 6, recording QC as Simon ("exclude" trial status matters only for condition-level analyses; it removes one Oddball subject). `trials_timing` column fixed in `src/preprocess.py` (Dec 1): Oddball 145, Timing 139 before recording QC.
- Effort: continuous back-fit and metrics about half a day of coding and checking (minutes of compute); condition level about one more day.
- **P4a.1 done (Dec 2, K5 only):** `scripts/p4a_backfit.py` → `results/features/microstates_oddball.csv`, `microstates_timing.csv` (columns `oddball_*`, `timing_*`, as `microstates_task.csv`), QC tables `results/tables/p4a_recording_qc_{oddball,timing}.csv`. Same preprocessing / back-fit functions as Rest and Simon. Pilot (5 per task, 3 PD / 2 control): coverage sums to 100%, median segment 92–104 ms, every state's median coverage 13–29%; full cohort 284 recordings in 4.5 min (12 workers), all recordings pass the same checks (median segment 92–112 ms). Subject rules: Oddball 145 (146 recordings; sub-P010 trial status "exclude"), Timing 139. Recording QC (template GEV robust z < −3 per task, with the **final** K5 templates, since these tasks are not refitted; Rest / Simon used the pass-1 templates): Oddball sub-P043, sub-P048; Timing sub-P040, sub-P048 → **Oddball 143 (95 PD / 48 control), Timing 137 (92 / 45)**. Flows in `results/tables/subject_flow.csv`; `oddball` and `timing` columns in `samples.csv`.
- **P4a.2 run (Dec 2; to review, Bohyeon):** `scripts/p4a_stats.py` → `results/features/p4a_generalization.csv`, `results/figures/chuong_p4a_generalization.png`. Per config: Task − Rest sign-flip test of the mean (10000 flips, seed 42), mean with 2000-resample bootstrap CI (median saved as a descriptive column); PD − control OLS with age and sex, HC3 CI and p; BH over the 10 tests per task. Simon computed with the same code as a reference (not a family). Task − Rest N: Oddball 142, Timing 136 (Simon 139); PD − control N (sex-complete): 142, 136 (Simon 139).
  - **E rises from Rest in both tasks:** Oddball +2.73 points [+1.34, +4.03], q 0.0005; Timing +1.73 [+0.10, +3.31], q 0.049 (Simon +1.80, q 0.0055).
  - **PD lower E in both tasks:** Oddball −6.16 [−9.12, −3.20], q 0.0004; Timing −3.73 [−6.85, −0.62], q 0.035 (Simon −4.03, q 0.0055).
  - **PD higher B in Oddball, not significant in Timing:** Oddball +3.10 [+0.98, +5.21], q 0.014; Timing +2.56 [+0.08, +5.05], q 0.054 (Simon +3.83, q 0.0055).
  - Other: C down from Rest in all tasks (Oddball q 0.053, Timing q 0.020); B down from Rest in Oddball and Timing (q 0.036, 0.020; not in Simon); D up in Timing (q 0.005); PD higher A (q 0.020) and lower D (q 0.035) in Timing.
- **K4 side by side (Dec 2; descriptive, no tests; config `phase4.generalization.templates`):** `python scripts/p4a_backfit.py --k 4` → `results/features/microstates_oddball_K4.csv`, `microstates_timing_K4.csv`, QC `results/tables/p4a_recording_qc_{oddball,timing}_K4.csv` (same code; templates_K4.fif A, B, C, Central; Central stands for E). All checks pass (median segment 96–120 ms; 284 recordings in 5.4 min). K4 recording QC removes Oddball sub-C016, sub-P043, sub-P048, sub-P095 (141 left: 94 PD / 47 control) and Timing sub-P040, sub-P048 (137: 92 / 45). Rest from `microstates_task_K4.csv`. Coverage in percentage points:

  | Task | Measure | A | B | C | Central |
  |---|---|---|---|---|---|
  | Simon (ref., N 138 / 140) | Task − Rest, mean | +2.07 | −0.67 | −3.69 | +2.29 |
  | | PD − control, means | +2.98 | +3.50 | −2.28 | −4.19 |
  | Oddball (N 139 / 141) | Task − Rest, mean | +0.75 | −1.27 | −2.93 | +3.45 |
  | | PD − control, means | +2.13 | +2.12 | +2.39 | −6.64 |
  | Interval Timing (N 136 / 137) | Task − Rest, mean | +0.89 | −1.58 | −1.62 | +2.31 |
  | | PD − control, means | +4.56 | +1.99 | −2.88 | −3.67 |

  N = Task − Rest pairs / task sample. PD − control = difference of raw group means (no covariates). Same direction as K5: Central (≈ E) up from Rest and lower in PD in every task; B higher in PD.

### Phase 4b: deep learning (core)

- **Model:** EEGNet (Lawhern et al., 2018), **strictly subject-level cross-validation** (no person in both training and test).
- **Implementation:** plain PyTorch, Lawhern et al. (2018) EEGNet-8,2 defaults; no braindecode. Fixed seed; MPS (Apple GPU) with CPU fallback (`config.yaml` → `phase4.deep_learning`).
- **Input: Simon cue-locked epochs**, correct trials, −0.2 to 0.8 s, 64 channels, 128 Hz. Why: it is the task our features come from, it has about 300 labelled trials per subject (the most training samples), and it allows the **same 135 subjects and the same folds as Phase 3**.
- **Target: MoCA < 26** (primary), PD vs. control (secondary). A subject's prediction = mean of its trial probabilities.
- **Comparison:** **exactly the Phase 3 subjects and folds (repeat 1 of `phase3_folds.csv`, matched by subject_id), one 5-fold run**; AUC and Brier next to the logistic M0–M3 on the same folds.
- **Expected limitation:** about 135 subjects is small for deep learning; published baselines on this dataset found classical methods beat deep ones (reference to add); trials from one person are not independent.
- **Environment:** `requirements-dl.txt` (separate; `requirements.txt` unchanged); torch 2.5.1 installed in `.venv` Dec 2.
- **Settings fixed Dec 2 before any training:** `config.yaml` → `phase4.eegnet` (commit `13c84a1`): Adam 1e-3, batch 64, class-weighted cross-entropy, ≤ 100 epochs, early stopping (patience 10) on validation loss of 20% of the training subjects (stratified, subject-wise), per-channel z-score from the fitting subjects, dropout 0.25 (cross-subject setting; chosen over 0.5).
- **P4b run (Dec 2; to review, Seonwoo):** `scripts/p4b_eegnet.py`, `scripts/p4b_compare.py` → `results/features/p4b_eegnet_vs_logistic.csv`, `p4b_eegnet_oof.csv`, `p4b_logistic_diagnosis_oof.csv`; `results/tables/p4b_training_curves.csv`, `p4b_run_log.csv`; `results/figures/chuong_p4b_eegnet.png`.
  - **Device:** CPU. On MPS (torch 2.5.1) the gradients of this model differ from CPU by more than their own size (eval mode, same batch); the model could not overfit 6 subjects on MPS and reached 100% train accuracy on CPU. The script checks this at start and falls back to CPU (config: "CPU fallback"). Runtime 35.8 min (10 folds, about 3.6 min each).
  - **Sanity (fold 1, MoCA):** 43,308 trials, 148–373 per subject (median 338); 86 fitting / 22 validation / 27 test subjects, no subject in two splits; 41% impaired trials in fitting (class weights 0.85 / 1.22); training loss 0.53 → 0.05.
  - **Results (repeat 1, N 135, 95% bootstrap CI):** MoCA < 26: EEGNet AUC 0.524 [0.428, 0.623], Brier 0.285; EEG_LogReg 0.520 [0.422, 0.615]; M0 0.708, M1 0.676, M2 0.626, M3 0.674; ΔAUC EEGNet − EEG_LogReg +0.004 [−0.130, +0.135]. PD vs control: EEGNet 0.734 [0.640, 0.818], Brier 0.224; EEG_LogReg refit for diagnosis 0.697 [0.606, 0.782] (20-repeat averaged 0.688; mean over repeats 0.651); ΔAUC +0.038 [−0.098, +0.171].
  - **Reading:** EEGNet does not beat the 5-feature logistic model for either target; it carries diagnosis information (positive control works) but no MoCA information beyond chance. In every fold the validation loss was lowest after epoch 1 while training loss kept falling: the network memorises training subjects, the expected small-N cross-subject limitation.

### Remaining Phase 2 items (decision for each)

| Item | Decision | Owner (pending confirmation) | By |
|---|---|---|---|
| P2.6 novelty literature check | **Finish, short version** (needed for the contribution slide): literature search, key papers checked and contribution statement by Minseo | Minseo (search, check, statement) | Dec 5 |
| P2.5 error-trial E comparison | **Future work** (limitation on the slide); only if time, error-trial labels from the repo pipeline | Chuong (if time) | — |
| P2.4 permutation of the C group × window interaction | **Finish** (extends Bohyeon's existing code) | Bohyeon | Dec 3 |
| P2.1 meta-maps (Koenig 2024) | **Future work**; current P2.1 result goes on the "what is E" slide | — | — |
| P2.9 recovery slide | **Finish**: move the drafted slide into the shared deck | Chuong | Dec 4 |

**Status Dec 5:** P2.6 not delivered (contribution text agreed in `poster/novelty.md`; references TODO). P2.4 interaction delivered but not reproducible as delivered (D12, open). P2.5 error trials and P2.1 meta-maps stay future work.

### Owners (all pending confirmation)

| Task | Owner | Support |
|---|---|---|
| Config entries (Phase 3, Phase 4, Oddball / Timing rules), approved before results | Chuong | All |
| P3.1 feature table (K5 only; K4 if time, Sat) and P3.2 models: code and run | Chuong | Reviewers: Minseo (design, interpretation), Bohyeon (numbers) |
| Phase 3 slides, optional calibration plot | Minseo | Bohyeon |
| P4a.1 back-fitting, metrics, QC for Oddball and Timing: code and run | Chuong | — |
| P4a.2 statistics (one FDR family per task) and figures: code and run | Chuong | Reviewer: Bohyeon (stats, slides) |
| 4a condition level (if time) | Seonwoo | — |
| P4b EEGNet: code and run | Chuong | Reviewer: Seonwoo (setup review, interpretation, slide) |
| Integrate A1–A6 `overall_analysis` | Bohyeon | Chuong (archived Dec 6 in `A1-A6 analysis/`, as delivered; status in its README) |
| Robustness slide | Bohyeon | Chuong |
| P2.6 novelty (short): literature search, key papers checked, contribution statement | Minseo | — |
| Final deck assembly and verification | Chuong | All |

**Overload (resolved Dec 1):** Minseo held P2.1, P2.5, P2.6 and Phase 3. Now: P2.1 meta-maps and the P2.5 error-trial analysis are future work; Chuong writes the Phase 3 code and runs the P2.6 search; Minseo does the Phase 3 design review, interpretation and slides and the P2.6 check and statement; Bohyeon supports Phase 3; Seonwoo (finished P2.3, P2.5 support, P2.8) takes EEGNet.

### Schedule, Dec 1–7 (Dec 7 is a Monday)

| Day | Work |
|---|---|
| Tue Dec 1 | Plan review; owners confirm; config entries drafted and approved (Phase 3 features, Phase 4 rules); integrate A1–A6 code |
| Wed Dec 2 | Phase 3 feature table (K5) and models (first run); Oddball / Timing back-fit and QC; install torch, EEGNet data loader; P2.4 interaction permutation |
| Thu Dec 3 | Phase 3 primary result and K4 sensitivity (K4 condition features); 4a statistics per task; first EEGNet fold; P2.6 searches |
| Fri Dec 4 | EEGNet full 5-fold and comparison with logistic; 4a figures; robustness slide; P2.9 slide into the deck |
| Sat Dec 5 | Verification of every new result by Chuong; each owner drafts their slides; P2.6 contribution statement |
| Sun Dec 6 | Full deck, rehearsal, freeze |
| Mon Dec 7 | **Final presentation** |

**Minimum deliverable (must exist even if everything else slips):**
1. Phase 2 storyline (A1–A6) with one robustness slide.
2. Phase 3: ΔAUC of M3 vs. M2 (K5) with its CI, plus AUC / Brier of M0–M3.
3. Phase 4a: K5 task-level coverage for Oddball and Timing, one FDR family per task (E up from Rest; PD lower E, higher B).
4. Phase 4b: one EEGNet 5-fold run on the Phase 3 subjects and folds, compared with the logistic model; if it fails, an honest "set up but not completed" slide.
5. Limitations and future work slide (error trials, meta-maps, K4-without-Central, sample size).

**Risks:** six days; 57 impaired subjects for 10 features in M3 (about 6 events per feature, regularization needed); impairment confounded with PD; EEGNet with 135 subjects is likely to underperform and is not yet installed; Oddball / Timing config rules and the A1–A6 code must arrive before the analyses that depend on them.

## Phase 3: prediction

- [x] Config entries for Phase 3 (features, target rule, CV) approved before fitting (Dec 1)
- [x] Feature table K5 (135) (Dec 2). K4-with-Central (134) not built (P3.1 K5 only, Dec 2 decision)
- [x] M0–M3, primary ΔAUC M3 vs. M2 with bootstrap CI (Dec 2; −0.011 [−0.051, +0.028]); EEG_LogReg added. K4 side by side not run
- [ ] Optional: calibration plot, risk–coverage curve

## Phase 4: extensions (core now required)

- [x] 4a Oddball and Timing: config rules, back-fit K5 (and K4), metrics, QC; one FDR family per task (Dec 2; tests on 142 / 136)
- [ ] 4a condition level (if time)
- [x] 4b EEGNet: environment, data loader, subject-level CV, comparison with Phase 3 (Dec 2; MoCA AUC 0.524 vs EEG_LogReg 0.520; PD vs control 0.734)
- [ ] Not planned for the final: transition networks; novelty P3; task-to-rest transfer

## Final presentation and poster (dates per `README.md`, updated Dec 5)

- [ ] Mon Dec 7: 3-minute verbal research introduction, no slides (script: `poster/talk_script.md`)
- [ ] Wed Dec 9, 23:59: poster PDF (A0 portrait, `team#_poster.pdf`) by email to the TA; checklist in `poster/README.md`
- [ ] Mon Dec 14: poster session (printed poster)
- [x] Poster materials: `poster/` with results summary (every number, source and commit), novelty text, figure index (Dec 5, `0bbca07`)
- [x] Print-size figures with number checks: `scripts/poster_figures.py` → `poster/figures/print/` (Dec 5, `2d9fa9b`; subset-stability figure `60c3d82`)
- [ ] Prompt histories collected for submission

---

## Professor feedback (Dec 5)

This table maps each feedback item to where it is answered. "Uncommitted" means the work exists in the working tree but is not in git. Numbers for 1, 2, 3 and 6 are in `poster/results_summary.md` → "K validation".

| # | Feedback item | Where answered (file, commit) | Status |
|---|---|---|---|
| 1 | K = 5 vs K = 4 from the data (GEV, cluster criteria) | `results/templates/summary.json`, `k_selection.csv` (`245f2d2`). The metrics favour K = 4; K = 5 was chosen by team decision (this file, line 71, Oct 23) | done |
| 2 | Map visualisation (PCA / t-SNE / UMAP) | `template_analysis/` (`245f2d2`), embeddings of the per-subject maps coloured by state, K = 4–7; in-sample | done |
| 3 | Are D and E too similar? | `template_analysis/results/` (`245f2d2`): K5 template \|r\| D–E 0.26; nearest state to D is C (C–D distance 0.204); E has the lowest silhouette (0.213) | done |
| 4 | How well the states explain the data (GEV) | `summary.json` (`245f2d2`); per-task `*_gev_total` in the feature files (Rest 46.3, Simon 43.4, Oddball 42.2, Timing 40.3 %) | explained in text |
| 5 | Rest and task combined; task-specific refits | `summary.json` → `task_specific_by_k` (`245f2d2`), and the Rest-only / Simon-only K5 vs shared \|r\| ≥ 0.98 in this file, line 72 | done |
| 6 | Subset stability 15 → all; the K = 4 "D vs Central" switch | `scripts/k_validation_subset_stability.py`, `results/k_validation/subset_stability*.csv` (`e154ef4`); `poster/figures/print/fig_subset_stability` | done |
| 7 | Ablation without E (K = 4 / A–D only) | P4a K = 4 table (`0305172`). Dec 6: official K5 templates with E removed (A–D), back-fitted with the K5 pipeline: `scripts/ablation_noE.py`, `results/ablation_noE/`; side-by-side table in `poster/results_summary.md` → "Ablation without E". N2 ΔC holds (+2.43 pp, p_FWER 0.0024 over 2 tests); B in PD holds in Simon, not in Oddball; C Task − Rest holds in Timing, not in Simon; the E-related results can't be tested without E, and the group difference shows up in D instead. The A1–A6 K4 and K4-without-Central runs are archived in `A1-A6 analysis/` but unverified (inputs not in the repo, templates not from our pipeline) | done |
| 8 | Changes in A, B and D, not only C and E | `results/features/p4a_generalization.csv` (`b5d1d46`), all states × 3 tasks; P2.2 (`c1aff79`) | done |
| 9 | N2 and theta windows | `config.yaml` → `simon_conditions.windows_ms` (`f8f4319`); `docs/proposal.tex` (no citation yet) | explained in text |
| 10 | Eyes-open rest | Dataset Guide §3.5 (outside the repo); README.md | explained in text |
| 11 | Alpha / beta / ERP | P2.8 alpha/aperiodic adjustment (`8ee14e7`); ERP at Cz in `seonwoo_S1-S6_review` (`80bfae8`); beta not done | partial |
| 12 | Amplitude / GFP rest vs task | — | not done |
| 13 | Why E increases and not other states | P2.2 compositional (CLR) analysis (`c1aff79`) | done |
| 14 | Group difference with C or E as the variable | P2.4 (`2f756b2`): N2 ΔC PD − control +2.46, p_FWER 0.004. The theta − N2 interaction (`P2_4_updated/`) is uncommitted and does not reproduce (results_summary D12) | partial |
| 15 | C / E vs behaviour and clinical scores | RQ3 in `bohyeon 261112/` (`5e42983`); P2.5 (`8ee14e7`); P2.7 (`440c6a6`); Phase 3 (`4c3b349`). All null | done |
| 16 | Novelty / literature | `poster/novelty.md` (`2d9fa9b`). The reference list (P2.6, Minseo) has not been delivered | partial |
| 17 | Research question "from rest to task" assumes an order we don't know; clarify the order | `README.md` → Overall question and Order of recordings (Dec 5 docs commit): question reworded to "between rest and task"; order checked in the original OpenNeuro metadata (not documented; Simon before Oddball in 144 / 144; Rest time unknown). Same wording in `poster/`, `PROGRESS.md`, `docs/TEAM_TASKS.md` | done |

---

## Decision log

| Date | Decision | Agreed by |
|---|---|---|
| Oct 20 | Adopt "Rank 1" direction: rest-to-Simon microstate reorganization, with Phase 1 unsupervised only | All |
| Oct 20 | Recovery after conflict included as exploratory pilot (from "Rank 2") | All |
| Oct 20 | Spectral parameterization moved to Phase 2 as alpha control; prediction moved to Phase 3 | All
| Oct 20 | Shared rules adopted as in config.yaml (no objections) | All |
| Oct 22 | Microstate band-pass changed to 2-20 Hz to reduce muscle contamination; decided after draft templates, before any group or clinical results | Chuong |
| Oct 22 | GFP-peak outlier cut (per recording, over peak GFP values) and minimum peak distance (1 sample, pycrostates default) written explicitly into config.yaml; no change in behaviour | Chuong |
| Oct 22 | Recording QC: exclude a recording from microstate analyses if its template GEV robust z (median/1.4826·MAD, per task) < −3; fit full cohort → flag → refit once → stop; log subject_id, group, MoCA of each exclusion; sensitivity analysis with them included | Chuong |
| Oct 22 | Epochs back-fitted to the templates (Simon conditions and recovery pilot) filtered 2–20 Hz like the templates; 30 Hz low-pass kept for ERP plots only | Chuong |
| Oct 22 | Commit `e2fff64` (Milestone 2, already pushed) also contains Chuong's README edit ("~146 s (median)"); left as is to avoid rewriting shared history | Chuong |
| Oct 22 | Back-fitting uses temporal smoothing (pycrostates documented settings), to match the proposal. Decided after draft metrics showed short durations, but values taken from documentation, not tuned to results. No-smoothing kept as a sensitivity analysis | Chuong |
| Oct 23 | Primary K = 4 by the config k_selection rule on full-cohort group fits (silhouette and Calinski-Harabasz both best at K = 4; Davies-Bouldin ~1e15 and Dunn ~0 at every K, i.e. uninformative). `primary_k: 4` added to config.yaml | Chuong |
| Oct 23 | Recording QC (K = 4, pass 1) excluded: sub-P001 Rest (PD, MoCA 19, z = −3.72), sub-P040 Rest (PD, MoCA 27, z = −3.09), sub-P048 Simon (PD, MoCA 21, z = −4.84). At K = 5: sub-P001 Rest, sub-P048 Simon. Subjects with a flagged recording left out of the template refit; flagged recordings empty in the metric files (kept in `_qcincluded`) | Chuong |
| Oct 23 | State labels assigned automatically by polarity-invariant correlation with the approved draft A–D (Hungarian matching; extra maps E, F, G by explained variance); pending visual confirmation | Chuong |
| Oct 23 | Primary K set to 5 instead of the rule's K = 4: two of the four selection criteria (Davies-Bouldin, Dunn) were degenerate at all K, so the rule did not run as intended; and only K = 5 recovers canonical A-D (r >= 0.97 with the draft), with E separate. GEV gains also flatten after K = 5 (+2.0, +1.6, +0.9). Decided before any group or clinical analyses. K = 4 kept as a sensitivity analysis | Chuong |
| Oct 23 | Davies-Bouldin and Dunn removed from the K-selection rule (`k_selection_scores: [silhouette, calinski_harabasz]`); note the two remaining scores also rank K = 4 first, so K = 5 rests on the decision above | Chuong |
| Oct 23 | Labels visually confirmed: K = 5 A, B, C, D (canonical) and E (central maximum, opposite-sign temporal edges); K = 4 fourth map renamed 'Central' (C at K = 4 includes canonical D); K = 6, 7 automatic labels, sensitivity only. In config.yaml (`confirmed_labels`) | Chuong |
| Oct 23 | Primary files use the K = 5 recording QC: excluded sub-P001 Rest (PD, MoCA 19, z = −3.47) and sub-P048 Simon (PD, MoCA 21, z = −4.70); `_K4` file uses the K = 4 QC (adds sub-P040 Rest) | Chuong |
| Oct 23 | Milestone 4 choices written into config.yaml: QC per K; subjects with any flagged recording left out of the template refit (unflagged recordings still back-fitted); QC GEV on all of a recording's GFP peaks; labels by one-to-one matching, extra maps ordered by explained variance | Chuong |
| Oct 23 | Minseo unavailable until Oct 24: behavior (section 1) and recovery pilot moved to Chuong; PCA trajectories moved from Bohyeon to Chuong (optional); Minseo takes presentation-support tasks M1-M5 | Chuong |
| | | |
| Oct 23 | Simon error rates in `behavior.csv` follow the TEAM_TASKS spec (errors / responded trials); the Dataset Guide reference values use errors / all trials. Both reproduced; team to confirm which definition the RQ3 analyses use | Chuong |
| Oct 23 | Teammates use GitHub read-only (browse/download); outputs sent to Chuong, who integrates them and maintains PROGRESS.md | Chuong |
| Oct 23 | Template files (`results/templates/*.fif`, derived maps, no EEG) committed so teammates can download them; labels, peaks and QC tables stay git-ignored | Chuong |
| Oct 23 | Recovery pilot choices where the spec was open: Euclidean distance between state-probability vectors; probabilities over labeled trials (epoch-edge segments unlabeled); errors compared with random correct subsets of the same size (fewer trials inflate the distance); error measures need ≥ 10 errors; correct and error trials both need RT 150–1500 ms; split halves by odd/even trial number, each with its own baseline | Chuong |
| Oct 23 | Recovery pilot go/no-go (config: keep if reliability ≥ 0.5): keep overall recovery (0.97) and error effect (0.68, marginal); drop conflict effect (0.24) | Chuong |
| Oct 24 | Primary Simon error rate = errors / responded trials (pre-specified; separates commission errors from omissions); Guide definition kept as extra columns. Decided before any RQ3 analysis | Chuong |
| Oct 24 | Recovery files split by reliability: `recovery.csv` keeps the measures that passed (overall recovery, error effect); the failed conflict-recovery columns moved to `recovery_conflict_unreliable.csv` (do not use) | Chuong |
| Oct 24 | Epochs are resampled to 250 Hz (after filtering) before back-fitting; written into config.yaml (`simon_conditions.resample_before_backfit_hz`) | Chuong |
| Oct 24 | Behavior rules written into config.yaml (`behavior`): `simon_n_*` count all trials; no RT limit for behavior features | Chuong |
| Oct 24 | C5 (PCA trajectories of the recovery pilot) postponed to Phase 2 | Chuong |
| Nov 15 | Phase 2 revised after professor feedback (Nov 9): four validity checks plus interpretation and novelty questions; postponed items listed | Chuong |
| Nov 15 | The deck's new Phase 2 analyses "B7" and "B8" are called P2-B7 (conflict state contrast) and P2-B8 (conflict group windows) in all docs, to avoid a clash with Bohyeon's Phase 1 task IDs B7 and B8; script names unchanged | Chuong |
| Nov 15 | Main research question unchanged; Phase 2 scope narrowed to the C-down / E-up pattern. Final deck uses the original wording, including 'beyond resting EEG and behavioral tests' | Chuong |
| Nov 15 | All Phase 2 group analyses (P2.4 onward) use the sex-complete sample (136 people for the Simon conflict features; sub-P069 excluded because its sex is recorded as "F\|M"); in config.yaml (`phase2.group_sample`) | Chuong |
| Nov 15 | Phase 2 owners proposed, pending confirmation: P2.1 Minseo, P2.3 Seonwoo, P2.5 Minseo with Seonwoo, P2.6 Minseo, P2.8 Seonwoo | Chuong |
| Nov 15 | P2.1 owner confirmed: Minseo (other Phase 2 owners still pending confirmation) | Chuong |
| Nov 15 | P2.7 blink cleaning rule, fixed before any coverage result: in Rest recordings with no eye component removed, mark 0.5-s windows with Fp1 or Fp2 peak-to-peak > 100 µV (2–20 Hz, 250 Hz data) as BAD_blink and exclude them from back-fitting. Threshold justified by the Fp amplitude distribution of recordings with eye components removed (config `phase2.blink_cleaning`) | Chuong |
| Nov 15 | P2.1 primary: centered Pearson \|r\| on common channels; interpolation diagnostic only | Chuong |
| Nov 17 | P2.7 remaining reruns defined before any result (config `phase2.blink_sensitivity_reruns`): Rest-based group results (RQ1 mixed-model group terms, reorganization, RQ3 group models and correlations) with blink-cleaned Rest; P2-B7 / P2-B8 without the Simon recordings that had no eye component removed; a result holds if its sign and its side of FDR q = 0.05 are unchanged | Chuong |
| Nov 17 | P2.2 part 1 defined before any result (config `phase2.probability_dependence`): N = 139 from `microstates_task.csv`; share of non-C time X / (100 − C) for A, B, D, E; redistribution excess reported with it (same null, not tested separately); CLR changes A–E and log(E/X) for X = A, B, D; paired Wilcoxon; one FDR family "P2.2" of 12 tests; blink-cleaned Rest as sensitivity | Chuong |
| Nov 18 | P2.2 part 2 defined before any result (config `phase2.probability_dependence_part2`): per recording, mean \|r\| of all labelled samples with each template A–E (GFP peaks as reported sensitivity); runner-up template of each sample (best of the four other than its primary label): share of E samples with runner-up C and of C samples with runner-up E; Simon − Rest, paired Wilcoxon, N = 139; one FDR family "P2.2 part 2" of 7 tests; blink-cleaned Rest as sensitivity | Chuong |
| Dec 1 | K = 5 stays the primary template, justified a priori: it recovers canonical A–D (r ≥ 0.97) and keeps C and D separate; the N2 conflict effect lives in C, which K = 4 merges with D. We don't claim K = 5 is statistically optimal | Agreed: Chuong, pending team confirmation |
| Dec 1 | K4-with-Central is the sensitivity solution; K4-without-Central goes in the limitations only (no E-like state; its templates are not from our pipeline) | Agreed: Chuong, pending team confirmation |
| Dec 1 | templates are not chosen by predictive performance (same problem as choosing by significance) | Agreed: Chuong, pending team confirmation |
| Dec 1 | after the professor's feedback, one FDR-corrected analysis per question with robustness checks as backup; final storyline follows the A1–A6 "overall_analysis" structure (one FDR family per analysis); P2.2 / P2.4 / P2.7 / P2.8 / K4 on one robustness slide | Agreed: Chuong, pending team confirmation |
| Dec 1 | Phase 3 primary analysis = ΔAUC of M3 vs. M2 (MoCA < 26; 135 subjects; L2 logistic; repeated stratified 5-fold × 20), no other tests; K4 side by side. Phase 4 core (Oddball / Timing generalization, EEGNet) now required. Remaining Phase 2: finish P2.6 (short), P2.4 interaction permutation, P2.9 slide; P2.5 error trials and P2.1 meta-maps become future work. Final presentation Monday Dec 7 | Agreed: Chuong, pending team confirmation |
| Dec 1 | Phase 3 rules written to `config.yaml` (`phase3`) before any model: target MoCA < 26; N = 135 (K4: 134); M0 = age, sex, group; M1 + incongruent error rate, RT effect; M2 + Rest E, Rest B; M3 + Simon − Rest E change, N2 Δ(C), theta Δ(E); L2 logistic, repeated stratified 5-fold × 20 (seed 42), same splits for every model saved to `phase3_folds.csv`; scaling and inner 3-fold choice of C inside training folds; primary ΔAUC M3 vs. M2 on repeat-averaged out-of-fold probabilities, 95% CI from 2,000 subject bootstraps; no other tests; within-PD models and K4 descriptive only. C grid and inner scoring proposed, to confirm | Agreed: Chuong, pending team confirmation |
| Dec 1 | Phase 4a rules written to `config.yaml` (`subjects.oddball`, `subjects.intervaltiming`, `phase4.generalization`): subject rules as Simon (has_task, trial status ok / partial, nInterp ≤ 6, recording QC); "exclude" matters only for condition-level analyses; per task one BH family of 10 tests (Task − Rest coverage change A–E by sign-flip; PD − control task coverage A–E, OLS age + sex, HC3); `trials_timing` column fixed in `src/preprocess.py` | Agreed: Chuong, pending team confirmation |
| Dec 1 | Phase 4b rules written to `config.yaml` (`phase4.deep_learning`): plain-PyTorch EEGNet-8,2 (Lawhern 2018 defaults); Simon cue epochs, correct trials, −0.2–0.8 s, 64 channels, 128 Hz; target MoCA < 26 (PD vs. control secondary); subject = mean of trial probabilities; exactly the Phase 3 subjects and repeat-1 folds; one 5-fold run, fixed seed, MPS with CPU fallback; AUC / Brier next to logistic M0–M3. Training settings to fix before the run. Packages in `requirements-dl.txt` (torch not installed) | Agreed: Chuong, pending team confirmation |
| Dec 1 | (superseded Dec 2) Owners: Phase 3 code Chuong; Phase 3 design review, interpretation, slides, optional calibration Minseo; P2.6 search by Chuong (research agent), papers checked and statement by Minseo; A1–A6 owner = teammate who sent the A1–A6 PDFs (to name); others as proposed | Agreed: Chuong, pending team confirmation |
| Dec 2 | Owners updated: Chuong codes and runs P3.1, P3.2, P4a.1, P4a.2, P4b; reviewers Minseo (Phase 3 design, interpretation), Bohyeon (Phase 3 numbers; P4a stats and slides), Seonwoo (EEGNet setup review, interpretation, slide); P2.6 search Minseo; robustness slide Bohyeon. P3.1 K5 only, Phase 3 K4 if time (Sat). Main question worded "differences in brain-state dynamics between rest and task" | Chuong, pending team confirmation |
| Dec 3 | P4b out-of-fold files committed without the label column; README data note: public CC0 data, subject IDs encode group, committed labels | Chuong |
| Dec 5 | Poster decisions D1–D14 (`poster/results_summary.md` → Discrepancies): flow 149 → 147 → 141 → 139 → 136 → 135; test Ns Oddball 142 / Timing 136; model name EEG_LogReg; N2 ΔC reported only as p_FWER 0.004; cite Zanesco 2020 (not 2021a). D12 (P2.4 interaction) open | Chuong |
| Dec 5 | K = 5 stays primary (Dec 1 decision unchanged). Professor's K questions answered with the existing per-subject maps only: template separation (`template_analysis/`, `245f2d2`) and subset stability (`e154ef4`); no other result changed | Chuong |
| Dec 5 | `results/templates/summary.json`, `k_selection.csv` and `results/k_validation/*.csv` committed despite the `results/**` ignore rule (no demographics; needed to cite K numbers) | Chuong |
| Dec 5 | Research question reworded after the professor's feedback: "differences in brain-state dynamics **between rest and task**" (was "from rest to task"), because the Rest–task recording order is not documented. Results are described as Task − Rest differences, not changes over time | Chuong (professor's request) |
| Dec 9 | MoCA-failure diagnostics (`docs/diagnostics/moca_failure.md`, `d91f659`): no label, join, fold, orientation, scaling or leakage bug; the pipeline reproduces the published Cz delta–MoCA correlate within PD (ρ +0.26; Singh et al. 2023). Two design issues found that lower the numbers: (1) pooled out-of-fold AUC over folds with unequal class balance (PD target on MoCA-stratified folds: PD fraction 0.44–0.89 per fold; subsets restricted from the 135 folds); (2) EEGNet v1 chose epoch 1 in 10/10 runs and its MoCA validation loss was already above ln 2 there (subjects memorised within the first epoch). No committed result changed | Chuong |
| Dec 9 | **Evaluation v2** (`config.yaml` → `evaluation_v2`, pre-specified in `e6da477` before any v2 fold or model): folds stratified on the model's target. `phase3_folds_pd.csv` (135, PD) for every PD-vs-control model from now on; subsets re-stratified inside the subset (`folds_spectral_qc_moca.csv`, `folds_spectral_qc_diagnosis.csv`, `folds_within_pd_moca.csv`), never restricted from the 135 folds. MoCA on the 135 keeps `phase3_folds.csv` (already stratified; `src/evaluation.make_folds` reproduces it exactly). Every model reports pooled out-of-fold AUC (repeat 1 with bootstrap CI; mean over repeats) **and** mean within-fold AUC (`src/evaluation.py`). Spectral models: pooled AUC on re-stratified folds only, never the 20-repeat averaged probability AUC. Decided after the diagnostics, before the matched rerun; v1 files stay as the record | Chuong |
| Dec 9 | **EEGNet v2** (`config.yaml` → `phase4.eegnet_v2`, pre-specified in `e6da477` before any v2 training): validation loss at step 0 (untrained) and every 50 steps, best checkpoint (step 0 allowed), patience 10 evaluations; subject-balanced sampling (≤ 32 trials per subject per epoch; class weights over that sample); dropout 0.5 (Lawhern cross-subject default); diagnosis on `phase3_folds_pd.csv`; everything else as v1. Fold-1 sanity check (`72d6b6c`, validation only, no test predictions): diagnosis best validation loss 0.599 at step 200 (< ln 2 = 0.693, pass); MoCA 0.637 at step 500; step 0 chosen for neither. Full v2 run not started | Chuong |

## Blockers

| Date raised | Blocker | Who is blocked | Owner | Resolved? |
|---|---|---|---|---|
| Oct 21 | Simon epoch files don't carry a readable trial table (MATLAB `table`, not decodable by h5py). Checked all 147 subjects: `lock-cue` = one epoch per `trials.tsv` row; `lock-resp` = one epoch per row with non-missing `onset_response`. `beh_accuracy == 99` rows have a timeout `onset_response` (`rt_eeg` ≈ 1.0 s), so drop them in response-locked analyses. Use `src.io.match_trials`. Open point: epoch order assumed equal to TSV order (counts match; order not verifiable without MATLAB) | Minseo (recovery), Seonwoo | Chuong | Yes (Oct 24): order verified for all 147 subjects. Every cue (54,546) and response (53,315) epoch rebuilt from continuous data + onsets (Guide 4.1) matches the distributed epoch in the assumed order: max difference 2.4e-4 µV, 0 mismatching trials; a one-trial shift makes all trials mismatch (`notebooks/chuong_epoch_order_check.py`) |
| Oct 21 | sub-P048 (draft set) looks artifact-dominated: individual maps peak at AF8/Fp2, FC5/T7, TP10/I1; template GEV 16% vs 44% mean. No config rule covers this | Chuong (final templates) | Chuong | Yes. Draft: P048 replaced by P009. Data-quality wording resolved Oct 22: template-GEV robust-z recording QC (config `recording_qc`); it excludes sub-P048 Simon at every K |
| Oct 21 | Draft template states not yet matched to canonical A–D (config: visual inspection, fixed once). Needed before `microstates_task.csv` column names | Chuong, all | Chuong | Provisional labels on draft (Oct 22); final labels on final templates |
| Oct 22 | Task-level sanity check fails on durations: mean durations 44–57 ms (only 8% of subject×state values in 60–120 ms; median segment 36 ms, 22% at the 20 ms floor) with draft templates, 2–20 Hz, `min_segment_length` 5, no temporal smoothing. Proposal says back-fit "with temporal smoothing", config sets none. Bookkeeping verified (occ × dur = cov) | Chuong (task metrics), Bohyeon | Chuong | Yes (Oct 22): temporal smoothing from pycrostates 0.6.1 tutorial (factor 10, half window 10); no-smoothing kept as sensitivity |
| Oct 22 | Back-fitting is slow: pycrostates short-segment rejection ~10 min per Simon recording (0.1 s without it); 15 subjects took 31 min with 8 parallel workers; full cohort ≈ 2–3 h per run | Chuong | Chuong | Yes (Oct 22): `ms.reject_short_segments` is the default; identical labels to pycrostates on all 15 subjects × Rest/Simon × smooth/no-smooth (`tests/test_backfit.py`, 64 passed); ~1.7 s per subject |
| Oct 23 | Full-cohort K = 4 (primary by config rule) has no map matching draft D (best r = 0.42): its 4th map is a central maximum with temporal-edge negativity (= K = 5 map E, 3.7–4.4% of GEV), while fronto-central D is merged into C (r = 0.95 with draft C, 0.86 with draft D). At K = 5, A–D match the draft at r ≥ 0.97. Column `*_D` at K = 4 is therefore not canonical D | Chuong, Bohyeon, Seonwoo (anyone using K = 4 labels) | Chuong | Yes (Oct 23): primary K = 5; K = 4 fourth map renamed 'Central' (sensitivity) |
| Oct 23 | Davies-Bouldin (~1e15) and Dunn (~0) are degenerate for every K with pycrostates' distance (\|1/r\| − 1 explodes for near-orthogonal maps); the K choice rests on silhouette and Calinski-Harabasz (both K = 4) | Chuong | Chuong | Yes (Oct 23): both removed from the K-selection rule in config.yaml |
| Nov 2 | Bohyeon sent `src/stats.py` and the B2–B6 outputs but not the B2–B6 analysis code (handoff rules ask for code with outputs); key numbers were reproduced from repo files, the rest can't be audited. Open fixes: mixed models (B2), B5 with state E, one RQ3 FDR family, mean durations and Mann–Whitney check, sub-P001 in conflict analyses (B6) | Chuong (integration), team (RQ3 slides) | Bohyeon | Yes (Nov 7): code and all requested fixes delivered in `bohyeon_adjusted/`; small follow-ups listed in `docs/TEAM_TASKS.md` (Rest data in `rest_meandur_*` tests, unsent secondary outputs) |
| Nov 2 | Conflict effect: the config's primary feature is one distance per window, but `conflict.csv` holds per-state differences; Bohyeon used the L2 norm of the window-averaged difference vector. Team to agree the definition and which file holds it (checked: not related to trial counts, ρ ≈ −0.02 to −0.05) | Seonwoo, Bohyeon | Team | Partly (Nov 15): P2-B7 / P2-B8 work with per-state differences (Δ(C), Δ(E), D = Δ(E) − Δ(C)); the scalar distance in RQ3 is still Bohyeon's L2 version and not formally agreed |
| Nov 7 | The RQ1 mixed model's group term shows less state E at rest in PD (coverage −4.0 points, FDR p = 0.012; occurrence −0.34 per s, FDR p = 0.003; robust across optimizers, a Rest-only regression and Mann–Whitney). It is a group comparison on a feature outside the pre-specified RQ3 set, from a secondary model; decide how to present it (secondary or exploratory) | Bohyeon (RQ1/RQ3 slides), all | Team | Superseded (Nov 15): group results are now part of the Phase 2 plan (P2.4 permutation tests; presentation as secondary) |
| Nov 15 | Normative-template comparison (Zanesco et al. 2020, 2021a) was reported in the Nov 9 deck, but its code is not in the repo and its owner is not recorded | P2.1 | Minseo | Yes (Nov 15): code and results in `P2_1/`, verified |
| Nov 16 | Bohyeon's Nov 15 delivery (`1115 bohyeon/`) has results and figures but no code or README, so its methods can't be checked (handoff rules ask for code with outputs) | Chuong (integration) | Bohyeon | No |
| Nov 16 | P2-B8 FDR family: with all five states (family of 15, `1115 bohyeon/state_prob`) only N2 Δ(C) survives; theta Δ(E) (FDR p 0.044 in P2-B8) does not (0.17). Agree which family is primary | P2-B8, P2.4 | Team | No |
| Nov 16 | Bohyeon's transition analysis (`1115 bohyeon/transition_prob`) overlaps P2.3 (Seonwoo, pending confirmation); one owner and one method needed | P2.3 | Team | No |
| Nov 16 | Trial-count confounds in Bohyeon's Nov 15 delivery: raw run counts (`state_observed_runs`) not normalized; transition divergence vs. conflict costs (`JSD_behavior`) explained largely by transition count (see the review note in Phase 2) | P2.5 | Bohyeon | No |
| Nov 18 | No one is assigned to produce the single-trial state sequences (cue-locked, A–E per sample) that the P2.4 segment-shuffle / Markov surrogates need; Seonwoo's S4 saved probabilities only, `results/labels/` has no trial structure, and P2.3's planned output is a summary table. Specified in `docs/TEAM_TASKS.md` (note after the Phase 2 table); first deliverable of P2.3 | Bohyeon (P2.4 transition surrogates), Seonwoo (P2.3) | Seonwoo to confirm (else Chuong writes the export) | Yes (Dec 1): Seonwoo delivered `p2_3_trial_label_sequences.csv` with P2.3 (`P2_3_Seonwoo/`); verified, used by Bohyeon's P2.4 step 5 |
| Dec 5 | `P2_4_updated/` (group × window interaction, p_perm 0.0007): its delivered sign-flip rows don't match its own script, so it is not committed and the interaction is not on the poster (`poster/results_summary.md` D12) | Poster (Finding 2) | Bohyeon | No |
| Dec 5 | `A1-A6 analysis/` (uncommitted) now has code, but its inputs (`data/K4*/condition_metrics.csv`, `src/overall_analysis/`) are not in the repo, so the K4 / K4-without-Central runs can't be rerun | Ablation without E (feedback item 7) | Bohyeon | Partly (Dec 6): archived as delivered; K4 / K4-without-Central still unverified; the ablation is now done in the pipeline (`results/ablation_noE/`, `13e882a`) |

## Daily log

| Date | Who | What was done | Next |
|---|---|---|---|
| Oct 20 | | | |
| Oct 21 | Chuong | Milestone 1: loading/preprocessing in `src/`, exclusion logged (Rest 149→149; Simon 149→147→141 after `trials_simon`; nInterp > 6 removed none; 35/149 Rest flagged `nICremoved == 0`); env + `requirements.txt` | GFP peaks and draft templates |
| Oct 21 | Chuong | Milestone 2: GFP peaks + two-level modified k-means; draft K = 4 templates (15 subjects, 10 PD / 5 C) saved to `results/templates/templates_K4.fif`; group GEV 68.1% on individual maps, 44.1% ± 12.5% on subjects' GFP peaks; `backfit` tested on Raw and Epochs; `match_trials`, `epochs_to_mne` helpers | A–D labels, P048 decision, then task-level metrics |
| Oct 22 | Chuong | Band-pass 2–20 Hz in config; draft K = 4 refit without sub-P048 (replaced by sub-P009, seed 42): group GEV 75.5%, template GEV 53.7% ± 9.0%; provisional A–D labels; tested proposed GEV data-quality rule (does not flag P048 on individual-fit GEV) | Team check of maps; QC rule wording; Milestone 3 |
| Oct 22 | Chuong | Milestone 3 (draft): back-fit draft K = 4 templates to Rest and Simon of the 15 draft subjects; `results/features/microstates_task.csv` (15 × 63); labels saved; coverage sums 100%, transition rows sum to 1, gev_total Rest 48.0% ± 10.6, Simon 48.2% ± 9.4 (vs 53.7% on GFP peaks); durations short (44–57 ms), see Blockers | Team decision on smoothing; final templates |
| Oct 22 | Chuong | Milestone 3 rerun with smoothing (factor 10, half window 10, min segment 20 ms): mean durations by state Rest 114–170 ms, Simon 115–171 ms; median segment 100 ms, 0% at the 20 ms floor; gev_total Rest 42.9% ± 10.0, Simon 43.1% ± 9.3; coverage and transition sums OK. No-smoothing sensitivity in `microstates_task_nosmooth.csv` (rho with smoothed 0.93–1.00). Fast exact back-fit + tests. Note: state C dominates sub-C049 (80% coverage, Rest and Simon) and sub-C004 Simon (58% vs 13% Rest); recheck on full cohort | Milestone 4: final templates on full cohort |
| Oct 23 | Chuong | Milestone 4: full-cohort templates K = 4–7 (two-level, QC two-pass, auto-labels vs draft), primary K = 4 by rule; task-specific templates; metrics for 149 subjects (primary smoothed, no-smoothing, K = 5, QC-included, Rest no-blink: 35/149 Rest recordings have nICremoved == 0). Sanity checks pass (coverage 100%, transitions sum to 1; median segment 100 ms, 0% at floor). sub-C049 not flagged by QC (z 0.07 Rest, 0.78 Simon); its state C coverage is high (97th/99th percentile) but 4 subjects are as high or higher (max 92%, sub-P051) | Morning: visual check of labels; K = 4 vs 5 decision |
| Oct 23 | Chuong | Switched primary to K = 5 and rebuilt primary files (K = 5 QC; sanity checks pass: coverage 100%, transitions sum to 1, median segment 96 ms, 0% at floor, gev_total Rest 46.3%, Simon 43.4%); confirmed labels applied (K = 4 'Central'); K = 5 task-specific templates (all \|r\| ≥ .98). State E descriptives: coverage median Rest 11.0%, Simon 12.1%; in Simon epochs (20 subjects) P(E) rises from .11 to a peak of .155 at 452 ms post-stimulus and .148 at +16 ms around the keypress, then drops; \|r\| = .09 with the first-draft muscle-like map. sub-C049 state C coverage at K = 5: robust z 3.8 Rest, 4.7 Simon (QC not flagged). Cleared outputs from notebooks/test.ipynb | Hand over K = 5 features to Bohyeon/Seonwoo |
| Oct 23 | Chuong | Task board `docs/TEAM_TASKS.md` added (paths checked) and tasks reassigned (Minseo away until Oct 24). C1–C3 done: Simon RT 514.4 / 557.4 ms (reference 514.7 / 557.4), error rates 6.44% / 14.82% with the Guide's definition (errors / all trials; 6.84% / 16.27% with the spec's errors / responded trials); by group RT effect PD +47 / C +35 ms, incongruent errors PD 18.0% / C 8.5%; `results/features/behavior.csv` (141 × 9); summary for Minseo in `docs/behavior_sanity_checks.md` | C4 recovery pilot after approval |
| Oct 23 | Chuong | GitHub read-only workflow (`docs/SETUP.md`, templates committed). C4 recovery pilot on 140 subjects: split-half reliability (Spearman–Brown) overall recovery 0.97 (rank-based 0.81), conflict effect 0.24, error effect 0.68 (rank-based 0.57) → keep overall and error measures, drop conflict; robust to ending the window at +800 ms; `recovery.csv`, `chuong_recovery.png`, `docs/recovery_pilot.md` | C5 (optional PCA), C6 slides |
| Oct 24 | Chuong | Behavior: primary error rate errors / responded trials plus Guide-definition columns; recovery files split by reliability; config: epoch resampling and behavior rules; C5 postponed to Phase 2. Epoch-order blocker resolved (all 147 subjects, 0 mismatching trials). Slide draft `docs/slides_chuong.md` (C6) | Integrate teammates' outputs; finalize slides with Minseo |
| Nov 2 | Chuong | Reviewed Seonwoo's S1–S6 (`seonwoo_S1-S6_review/`) and Bohyeon's B1–B6 (`bohyeon/`) deliverables. Seonwoo: all config rules followed; ERP matches the Guide; 2 significant clusters (E and C, ≈ 350–580 ms); `conflict.csv` reproduced. Bohyeon: RQ1, JSD, coverage changes and RQ3 numbers reproduced; code for B2–B6, mixed models and several RQ3/B5 fixes still needed. `docs/TEAM_TASKS.md` updated; nothing integrated yet | Integrate outputs; request fixes from Bohyeon; agree conflict-effect definition |
| Nov 7 | Chuong | Reviewed Bohyeon's adjusted B1–B6 (`bohyeon_adjusted/`): code delivered; mixed models (all 60 reproduced with another optimizer), B5 with state E (k = 2, weak), B6 with one RQ3 family (108 tests, none FDR-significant), durations, Mann–Whitney, sub-P001 restored. Secondary finding: less E at rest in PD. B2, B5, B6 → done; small follow-ups listed in `docs/TEAM_TASKS.md` | Integrate teammates' outputs into the repo layout; agree conflict-effect definition and how to present the E finding |
| Nov 15 | Chuong | Verified Bohyeon's Phase 2 folder (`bohyeon 261112/`, README added): every checked slide number found in the outputs; E-validation correlations recomputed from the templates; P2-B7 (137) vs P2-B8 (136) differ by sub-P069 (sex "F\|M"); P2-B7 group test is unadjusted; normative-template code not in repo. Phase 1 statuses reconciled; Phase 2 plan revised after the Nov 9 feedback (P2.1–P2.9); docs/TEAM_TASKS.md updated | Assign TBD owners; start P2.2 and P2.7 |
| Nov 15 | Chuong | Follow-ups: no-blink coverage comparison (no-blink run = primary data on the same 106 subjects; C −3.00 → −2.41 points, FDR p 0.025 → 0.128); Bohyeon's inputs match the repo files by value (all five runs, `conflict.csv`); sex-complete sample rule for Phase 2 in config; limitations recorded; owners proposed (pending confirmation). Meeting PDF left untracked (author name in its metadata) | Confirm owners; continue P2.2 and P2.7 |
| Nov 15 | Chuong | Part A: meeting note committed without author metadata (`docs/meetings/ND_meeting_1107.pdf`); P2.1 owner confirmed (Minseo); `subjects.csv` and `behavior.csv` match Bohyeon's inputs by value | Part B (blink follow-up), Part C (P2.1 verification) |
| Nov 15 | Chuong | Part B (P2.7): the 33 Rest recordings without eye-component removal match the 106 on group, sex, age and MoCA but have higher Rest C (33.1% vs 22.0%); blink cleaning (Fp > 100 µV, 0.5 s; rule committed before results) marks time in 20 of 35 recordings; with cleaned Rest, Simon − Rest coverage: E +1.67 (FDR p 0.002), A +1.95 (0.040), C −2.26 (0.072) | Part C (P2.1 verification) |
| Nov 15 | Chuong | Part C (P2.1): Minseo's normative-template comparison integrated in `P2_1/` with a repo script and README (sources of all 12 template sets; .set files not committed). Method verified (centred \|r\|, name-matched common channels = common-average reference); Zanesco 2020 0.868 and 2021a 0.843 reproduced, all matrices within 5e-7. E's best match is an E-type map in 3 of 12 sets; A–D controls match in 10–12 of 12; within-set baseline max 0.68–0.88. Koenig 2024 meta-maps still missing | Next: P2.2; Minseo continues P2.1 (meta-maps, coordinates, uncertainty) |
| Nov 16 | Chuong | Reviewed Bohyeon's Nov 15 delivery (`1115 bohyeon/`, results only): `state_prob` reproduces P2-B8's N2 Δ(C) (theta Δ(E) does not survive a 15-test family); raw run counts likely a trial-count effect; transitions overlap P2.3 (only control theta D → E survives); divergence from Rest mostly null; divergence vs. conflict costs in PD largely explained by transition count. Per-member Phase 2 tables added to `docs/TEAM_TASKS.md` | Ask Bohyeon for the code; agree P2-B8 FDR family and P2.3 ownership |
| Nov 17 | Chuong | P2.2 part 1 (definitions fixed in config first): E's share of non-C time +1.83 points (FDR q 0.0035), CLR E +0.18 (q 0.0003), E rises relative to B and D; proportional redistribution of C's time explains only about a third of E-up (expected +0.61 vs observed +1.80). Same with blink-cleaned Rest | P2.2 part 2 (spatial correlation over time, second-best labels) |
| Nov 17 | Chuong | P2.7 done (rules fixed in config first): with blink-cleaned Rest, all RQ1 mixed-model and RQ3 results keep their conclusions (PD less E at rest, q 0.010); without the 9 Simon recordings lacking eye-component removal, P2-B7 holds and P2-B8 keeps N2 Δ(C) (q 0.010) and the C interaction, while three borderline results (q 0.041–0.044) move to 0.059–0.069 with unchanged estimates | P2.2 part 2 |
| Nov 18 | Chuong | P2.2 part 2 (definitions fixed in config first): mean \|r\| with E rises (+0.007, q 0.012) while C, B, D fall; E samples have C as runner-up less often in Simon (q 0.035), and every state gains E as runner-up, so E-up is not mainly relabelled C frames; E not significant at GFP peaks (p 0.16). Same with blink-cleaned Rest. P2.2 done. P2.9: slide drafted with P2.2 and P2.7 slides (`docs/slides_chuong_final.md`) | Add slides to the shared deck; integration |
| Nov 30 | Chuong | Bohyeon's P2.4 received (`P2_4_bohyeon/`) and reviewed: steps 1–2 reproduced (≤ 1e-13); N2 Δ(C) PD − control survives Freedman–Lane + max-statistic (p_FWER 0.004), N2 D and theta Δ(E) do not; sign-flip agrees with parametric tests. Transition surrogates (theta E → C excess in both conditions, no group difference) not verifiable: the per-trial sequences and P2.3 tables were not delivered. Two per-subject files with demographics git-ignored. P2.7 figure for slide 2 | Ask for the sequence file and P2.3 code; permutation for the C interaction |
| Dec 1 | Chuong | Seonwoo's P2.3 and P2.8 received (`P2_3_Seonwoo/`, `P2_8_Seonwoo/`, dated Nov 18) and verified: P2.3 reruns byte-identical and agrees with Bohyeon's independent implementation (3e-14); no C↔E condition difference survives correction. P2.8 rerun gives the same FDR decisions in all 1,013 tests; PSDs match raw EEG (1.5e-13); N2 Δ(C), the C interaction, E-up and Rest E in PD survive alpha / aperiodic adjustment, not in every specification. P2.4 step 5 now verified. Dataset copies, the 427 MB sequence file and per-subject demographic files git-ignored | P2.5 (Minseo, Seonwoo); P2.4 interaction permutation; P2.1 meta-maps |
| Dec 1 | Chuong | Seonwoo's P2.5 support package (`P2_5_Seonwoo/`) reviewed: all 5 tables reproduce (≤ 2e-12); Δ(E) vs. error rate null (p 0.63); errors 114 ms faster; E rises with RT in congruent trials (possible keypress-timing effect); late-window PD effect is post-selected; error-trial EEG not computed (Minseo's private file unavailable) | Error-trial labels from the repo pipeline; Minseo's P2.5 / P2.6 archive into the repo |
| Dec 1 | Chuong | Phase 3–4 plan written after the professor's feedback (read-only feasibility checks: Phase 3 sample 135, MoCA < 26 57 / 78; K4 task coverage exists, K4 condition features missing; Oddball 145, Timing 139 with Simon-like rules; back-fitting takes minutes; torch not installed). Final date filled: Dec 7 | Team confirms owners and decisions; config entries |
| Dec 1 | Chuong | Plan agreed: Phase 3 / 4a / 4b rules written to `config.yaml` before any result; `trials_timing` fix in `src/preprocess.py` (Oddball 145, Timing 139 pass the subject rules); `requirements-dl.txt` added (torch not installed); owners updated; teammates' P2.3 / P2.4 / P2.5 / P2.8 packages, P2.7 figure and slide draft committed (files with group / age / sex and dataset copies left out) | P3.1 feature table and folds file; Oddball / Timing back-fit (after review) |
| Dec 2 | Chuong | Docs: owners updated, P3.1 K5 only, question wording, timing limitation. P3.1: Phase 3 features and folds (135; 57 / 78; checks pass). P3.2 K5: M0–M3 AUC 0.723 / 0.719 / 0.707 / 0.696; primary ΔAUC M3 − M2 −0.011 [−0.051, +0.028], no added value; within PD 0.660 → 0.568. Committed on branch `phase3` (not pushed) | Review by Minseo (design, interpretation) and Bohyeon (numbers); P4a.1 |
| Dec 2 | Chuong | Phase 3 EEG_LogReg model (EEG features only; AUC 0.589, mean over repeats 0.574 ± 0.029; repeat 1 0.520) appended, existing rows unchanged. P4a.1: K5 back-fit of Oddball (143 after QC) and Timing (137); pilot and full-cohort checks pass; 4.5 min. P4a.2: E up from Rest in both tasks (q 0.0005, 0.049); PD lower E in both (q 0.0004, 0.035); PD higher B in Oddball (q 0.014), not Timing (q 0.054). Branch `phase4a` (not pushed) | Review P4a.2 (Bohyeon); P4b EEGNet setup |
| Dec 2 | Chuong | `phase4b`: K4 side by side for Oddball / Timing (descriptive; same direction as K5). EEGNet settings pre-specified in `config.yaml` before training (dropout 0.25). MPS gradients wrong in torch 2.5.1 → CPU; 35.8 min. EEGNet MoCA AUC 0.524 vs EEG_LogReg 0.520 (ΔAUC +0.004 [−0.130, +0.135]); PD vs control 0.734 vs 0.697 (ΔAUC +0.038 [−0.098, +0.171]); no gain beyond the CI. Branch `phase4b` (not pushed) | Review P4b (Seonwoo); slides |
| Dec 3 | Chuong | Label column dropped from committed P4b out-of-fold files (`5c00b09`); README data note (`649299f`) | Poster |
| Dec 5 | Chuong | README final deadlines (`ce76159`). Poster materials in `poster/` (`0bbca07`): results summary with sources and commits, Discrepancies D1–D14, novelty text, figure index. Print-size figures (`2d9fa9b`): `scripts/poster_figures.py`, six figures, every drawn number checked against the results summary. `P2_4_updated/` not integrated (D12) | Professor's feedback |
| Dec 5 | Chuong | Professor's feedback (read-only audit, then two requested items): `template_analysis/` made reproducible and committed (`245f2d2`; silhouette CSVs byte-identical to Nov 22; summary.json, k_selection.csv); subset stability 15 → all at K = 4 / 5 for shared, Rest-only, Simon-only maps (`e154ef4`, 306 fits, 14 s); numbers in `poster/results_summary.md`, `fig_subset_stability`, feedback table above (`60c3d82`) | Poster PDF by Dec 9 |
| Dec 5 | Chuong | Research question reworded to "between rest and task" (README, PROGRESS, TEAM_TASKS, poster docs, `fig_E_across_tasks` label). Recording order checked in the original OpenNeuro metadata: not documented; file numbers Rest 1 / Simon 3 / Oddball 4 / Timing 5; Simon before Oddball in 144 / 144 (same day, median 19 min); Rest time unknown | — |
| Dec 6 | Chuong | Ablation without E (professor's item 7). Rules set before running; results reported as they came out. Templates: `templates_K5.fif` minus E. Back-fit and QC as K5 (the QC recomputed for A–D drops 2 more Timing recordings: sub-C023, sub-P018). `scripts/ablation_noE.py` → `results/ablation_noE/` (generalization_noE.csv, conflict_noE.csv). Runtime 5.3 min for 574 continuous recordings and 1.0 min for 136 subjects' Simon epochs. Checks: K5 inputs reproduce p4a_generalization.csv exactly; the epoch code reproduces conflict.csv (5e-13). Results: N2 ΔC PD − control +2.43 pp, p_FWER 0.0024 (K5 +2.46; 2-test family 0.0016, official 6-test 0.004), so it holds. B PD − control: Simon q 0.019 (holds), Oddball q 0.064 (does not hold), Timing q 0.11 (not significant in either). C Task − Rest: Simon q 0.10 (does not hold), Timing q 0.014 (holds). Former E samples go to C 31–34%, D 30–34%, A and B about 18% each; Simon − Rest: less to C (−2.3 pp), more to D (+1.7 pp). Without E, PD − control appears in D (Oddball −5.98, q 0.006; Timing −6.41, q 0.014). Side-by-side table in `poster/results_summary.md` | Poster: decide whether to mention |
| Dec 6 | Chuong | Bohyeon's A1–A6 (received Dec 5) committed as an archive in `A1-A6 analysis/`, with code and outputs as delivered and nothing rerun; README added. Checked against committed files: A2 Simon PD − control matches p4a exactly (q differs for D because the family is 5 tests, not 10); A5 theta matches P2.4 exactly; A5 N2 is close but not exact (ΔC +2.4635 vs. +2.4629 pp; input `condition_metrics.csv` not in the repo); A5 permutation p not comparable (seed 20261126, max-T over 15 tests). K4 / K4-without-Central unverified; K4noC N2 ΔC (+1.08 pp, p 0.16) superseded by `results/ablation_noE/`. No file over 50 MB | Bohyeon: send `condition_metrics.csv` to explain the N2 difference |
