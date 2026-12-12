# Cue card: walking the poster (UG5)

Keywords only. Say it in your own words and point at the figure as you go. Full answers are in `qa_bank.md`.

**30-second hook:** "Brain states in Parkinson's differ from controls at rest and in three tasks, but they track the disease, not cognition. No model we tried beats age, sex and diagnosis."

| § | Point at | Say (keywords) | Numbers to have ready |
|---|---|---|---|
| 1 Background | text | PD → cognitive decline · EEG cheap · microstates = a few scalp patterns, ~100 ms each · gap: rest + tasks, shared maps, prediction · **question: do task maps add beyond rest EEG + behaviour?** | — |
| 2 Data | schematic | OpenNeuro · 100 PD / 49 controls · 64-ch · rest + 3 tasks · fit on Rest + Simon → 5 shared maps → back-fit to all 4 → coverage, ΔC → stats / ML | 149 → 139 → 136 → 135 · 57 MoCA < 26 |
| 3 How many states | 3a maps, then 3c, then Why K = 5 | draft K = 4 → full K = 5 · K = 4 unstable, loses D or E · K = 5 stable from n = 90 · E matches the literature · embeddings are illustration only | silhouette 0.642 vs 0.500 · E vs Zanesco |r| 0.868 |
| 4 Finding 1 | fig 4 | E up in every task vs rest · PD less E in every task · PD more B (Timing only same direction) | Task − Rest +1.80 / +2.73 / +1.73 pp · PD −4.03 / −6.16 / −3.73 pp · B +3.83 / +3.10 pp |
| 5 Finding 2 | fig 5, then robustness table | conflict trials: controls drop C in the N2 window (200–350 ms, mentioned in page 9 of the Dataset guide), PD don't · timed state effect, not theta power · holds without E, blink exclusion, alpha adjustment | −1.96 vs +0.44 pp · diff +2.46 pp, p_FWER 0.004 |
| 6 Prediction | callout, then fig 6 | adding layers M0 → M3 doesn't help · EEG alone ≈ chance for MoCA · but EEG detects PD → pipeline works · deep models (EEGNet, LaBraM) same story | AUC 0.723 → 0.696 · ΔAUC −0.011 [−0.051, +0.028] · PD: EEGNet 0.734 |
| Close | conclusion box | disease, not cognition · limits: order, levodopa, MoCA screen, N = 135 · next: bigger cohorts, continuous MoCA, fine-tuning, external validation | — |

**Hand-offs:** end your section with a one-line bridge to the next person, e.g. "…so E tracks the task. Then we asked about conflict — [name]?"

**If a judge interrupts:** answer, then say "where was I — section N", and continue. Don't restart.

**Practice:** the 30 s, 2 min and 5 min versions. Do the swap drill: everyone presents one section that isn't theirs.

---

# In depth: what each part means and how to defend it

For each part: the background, what each method and number means, how to interpret the result, and the judge questions most likely to come up (Q → A). Sources: `config.yaml`, `results_summary.md`, Dataset Guide (DG).

## Glossary: words used on every part of the poster

| Term | Meaning |
|---|---|
| **Microstate map** | The pattern of voltage across all 64 electrodes at one moment (a "scalp map"). |
| **GFP** (global field power) | The standard deviation across the 64 electrodes at one time point: how strong the whole-scalp field is at that moment. |
| **\|r\|** | The absolute Pearson correlation between two maps across electrodes. 1 = identical shape, 0 = unrelated. It is *absolute* because a map and its sign-flipped version count as the same state (EEG oscillates, so polarity flips constantly). We call ≥ 0.9 a match. |
| **Coverage** | The % of time a state is active. Differences are in **percentage points (pp)**: 30% → 32% is +2 pp. |
| **GEV** (global explained variance) | How much of the EEG at the GFP peaks the template maps explain. It is ~57% for K = 5 (subject mean 0.568). |
| **q** | Benjamini–Hochberg FDR-corrected p value. It controls the share of false positives among the results we call significant. |
| **p_FWER** | Family-wise corrected p: the chance of *any* false positive across the whole family of tests. It is stricter than q. |
| **AUC** | The probability that the model ranks a random impaired person above a random unimpaired one. 0.5 = coin flip, 1 = perfect. |

## 1 Background

- **Why PD + cognition:** many people with PD develop cognitive impairment. MoCA (a 30-point screening test; < 26 = possible impairment) takes a clinician and is affected by education and practice. EEG is cheap and repeatable.
- **Why microstates:** they summarize the whole-brain field as a sequence of a few states lasting ~100 ms each. That turns noisy 64-channel data into a few interpretable numbers per person (coverage per state).
- **The gap:** PD microstate studies are mostly resting-state only, each with its own maps. Nobody had used *one shared set of maps* across rest and several tasks, or tested whether microstates *add* cognitive information beyond simple measures.
- Q: *Why MoCA < 26 and not continuous MoCA?* → < 26 is the standard screening cutoff and gives a clinically meaningful yes/no. Continuous MoCA is listed as future work.
- Q: *Why "task microstates"?* → Tasks push the brain into states that rest doesn't. If cognition shows anywhere, it should be in how the brain *responds* to a task.

## 2 Data and pipeline

**Data (DG §1, §6):** University of Iowa, OpenNeuro, CC0. 100 PD / 49 controls. 64 channels at 500 Hz. Rest (eyes open, median 146 s), Simon, Oddball, Interval Timing. The course team had already cleaned the data: line noise removed, 0.1 Hz high-pass, bad channels interpolated, average reference, eye artifacts removed with ICA (ICLabel eye probability ≥ 0.80; ~1.6 components per recording).

**Subject flow, and which decision removes each person** (rules fixed in `config.yaml` *before* looking at results):

| Step | N | Removed | Why |
|---|---|---|---|
| Rest recorded | 149 | — | everyone with Rest |
| Simon recorded | 147 | 2 | no Simon recording |
| Simon trial status | 141 | 6 | the dataset flags their Simon trial labels as unusable ("exclude") |
| Recording QC | 139 | 2 | template GEV robust z < −3: the recording fits the group maps far worse than everyone else's (1 Rest, 1 Simon) |
| ≥ 40 correct trials per condition | 136 | 3 | too few trials for a reliable condition contrast (conflict analyses) |
| Complete covariates | 135 | 1 | sex missing or conflicting (prediction models need sex); 57 of 135 have MoCA < 26 |

Oddball and Timing have their own samples (142 and 136), because not everyone did every task.

**Pipeline, step by step:**
1. **Filter 2–20 Hz, resample to 250 Hz.** This is standard for microstates; we raised the low edge and lowered the high edge from the original 1–40 Hz to cut muscle noise.
2. **Find the GFP peaks.** At GFP peaks the field is strongest, so the signal-to-noise ratio is best and the map shape is most stable. Between peaks the map stays about the same, so peaks represent the states well. Peaks above mean + 3 SD are dropped as artifacts. Each person contributes an **equal number of peaks from Rest and Simon** (≤ 3000 each), so neither recording dominates.
3. **Modified k-means, two levels.** First per person, then those per-person maps are clustered at group level. "Modified" means polarity-invariant (it uses |r|). 100 random restarts, seed 42. Result: 5 template maps (695 per-person maps from 139 people).
4. **Label A–E.** One-to-one matching (Hungarian) to the canonical draft A–D by |r|. The extra map is E. Then visual confirmation.
5. **Back-fit.** Every time sample of every recording, in all 4 tasks, gets the label of the best-matching template (|r|). Light temporal smoothing (84 ms window) and a minimum segment of 20 ms remove one-sample flicker.
6. **Features.** Coverage per state per recording; ΔC in the Simon conflict windows. Then statistics and ML.

- Q: *Why fit on Rest + Simon only?* → They were the paired recordings in the main plan (the rest-vs-task question). Shared maps let us compare tasks and groups on the *same* states. Oddball and Timing were back-fitted with the same maps to test whether the result generalizes.
- Q: *Doesn't fitting on Simon bias the Simon results?* → The same maps are used for every person and both groups, so group comparisons aren't biased. The Rest-only and Simon-only fits (3c) give similar maps (Rest-only E vs Simon-only E |r| 0.948).
- Q: *Why only GFP peaks?* → Standard practice (Pascual-Marqui 1995; Michel & Koenig 2018): peaks are the high-SNR, stable moments. Back-fitting then labels *all* time points.

## 3 Unsupervised learning: how many states?

- **3a, map progression:** draft K = 4 on 15 people → full cohort K = 4 (138) → K = 5 (139). The canonical maps are reproduced almost perfectly (draft A–D vs K5 A–D |r| 0.969–0.993).
  - The draft has no E (its best match to E is only 0.474).
  - Full-cohort K = 4 has no D: its C covers both C (0.986) and D (0.882).
  - Only K = 5 has both.
- **3b, embeddings:** each dot is one person's map, placed with PCA, UMAP or t-SNE using distance = 1 − |r|. At K = 4, C is the biggest cluster (241 maps) because it absorbs D. At K = 5, C and D separate. **In-sample, illustration only.** E has the lowest silhouette (0.213), so it is the least compact state.
- **3c, subset stability:** we refit on 10 random subsets at each size (n = 15, 30, 60, 90, 120; 2:1 PD:control) to see which maps come back.
  - K = 4: the 4th map flips between D-like and E-like depending on the sample (D-like in 4 of 10 subsets at n = 15, which is why the draft found a D).
  - K = 5: D and E come back in every subset from n = 90 (|r| ≥ 0.9).
- **Silhouette** (−1 to 1): how much closer each map is to its own cluster than to the next one. It favours *fewer, bigger* clusters, so it naturally prefers K = 4 (0.642 vs 0.500).
- **Validation against published maps:** our five maps vs the published K = 5 maps (Zanesco 2020): A 0.969, B 0.972, C 0.974, D 0.937, E 0.868. E's next-best match is only 0.431, so E is clearly E.
- Q: *You overrode the metric. Isn't that cherry-picking?* → K = 5 was a team decision on Oct 23, *before* any group or prediction results. K = 4 is unstable and merges two known states. We also report K = 4: Finding 1 holds descriptively.
- Q: *Is E real or noise?* → It matches the published E (0.868), it is reproduced in every subset from n = 90, and the Rest-only and Simon-only fits each find it. It is the least compact state (silhouette 0.213), so we say that openly.
- Q: *Why not K = 6 or 7?* → GEV gains flatten after K = 5 (0.568 → 0.584 → 0.593), and the extra maps aren't stable or canonical.

## 4 Finding 1: state E across tasks

- **Two tests per task:**
  - *Task − Rest* (within person): mean change, bootstrap 95% CI, sign-flip permutation p (10,000).
  - *PD − control* (between groups): linear regression adjusted for age and sex, with robust (HC3) standard errors.
  - BH correction over the 10 tests within each task.
- **Numbers:**
  - E is higher in every task than at rest: Simon +1.80, Oddball +2.73, Timing +1.73 pp (q ≤ 0.049).
  - PD have less E in every task: −4.03, −6.16, −3.73 pp (q ≤ 0.035).
  - PD have more B: Simon +3.83, Oddball +3.10 pp. Timing +2.56 pp is in the same direction but q = 0.054, so *not* significant.
- **Interpretation:** E rises whenever a task starts, in three very different tasks, so it behaves like a task-engagement state. PD show less of it everywhere, so their brains may engage this state less. This is a hypothesis, not a tested function.
- **Size:** PD − control (−4 to −6 pp) is about twice the task effect (+2 to +3 pp). The disease effect is the larger one.
- Q: *Is the rest–task difference just fatigue or order?* → Possibly. The task order isn't documented (Simon came before Oddball on the same day; the Rest time is unknown), so we say "rest vs task", not "task causes". The PD − control effects are within each task and don't depend on order.
- Q: *Medication?* → Patients were on levodopa, so we can't separate disease from medication. This is listed as a limitation.
- Q: *Does it depend on K?* → With K = 4, the E-equivalent map ("Central", |r| 0.986 with E) shows the same directions in all three tasks (descriptive).

## 5 Finding 2: conflict and state C (N2 window)

- **Background:** in the Simon task, the stimulus's side can mismatch the response hand (incongruent), which creates conflict. Errors on incongruent trials: PD 17.6% vs controls 8.4% (DG).
- **Measure:** cue-locked epochs, correct trials only, RT 150–1500 ms. Each time point is labelled with a state. P(C) = the share of trials in state C at each time point, averaged over 200–350 ms. **ΔC = P(C | incongruent) − P(C | congruent)**.
- **Why "N2":** DG p. 9 lists the N2 (fronto-central, 200–350 ms, larger on incongruent trials) as this task's conflict signature (Folstein & Van Petten 2008). The window was fixed in advance. It is a label only: we measure state C, not N2 amplitude.
- **Numbers:** controls ΔC −1.96 pp (CI −3.18 to −0.74, so a real drop); PD +0.44 pp (CI crosses 0). Group difference +2.46 pp, **p_FWER = 0.004**.
- **Test:** Freedman–Lane permutation (adjusts for age and sex by permuting residuals, with no normality assumption), 10,000 permutations. The *max-statistic over 6 tests* compares each result with the largest effect among all 6 in every permutation, which corrects for having tested 6 things.
- **Robustness table:** without state E +2.43 pp (p_FWER 0.0024); excluding recordings where no eye component was removed +2.47 pp (q 0.010, N 127); adjusting for alpha and aperiodic power +2.70 pp (q 0.0068, N 111). All hold.
- **Interpretation:** at the moment the brain detects conflict, controls briefly leave state C and PD don't. It is a *timing* difference in brain-state dynamics. Earlier PD conflict work measures theta *power*, a different kind of measure.
- Q: *Is it pooled or a group effect?* → A group difference in window means. The time course with both groups pooled shows C and E effects *later* (348–512 and 464–576 ms), not in the N2 window. Don't claim a pooled N2 effect.
- Q: *Did you see an N2 in your data?* → We didn't check our own ERP. The DG's Cz grand average shows the conditions separating from ~300 ms. The window is literature-based and set in advance.
- Q: *Any weaknesses?* → In two of six alternative alpha-adjusted specifications it is borderline (q 0.056 and 0.064). Say so.

## 6 Prediction

- **Setup:** 135 people, 57 with MoCA < 26. Logistic regression (L2-regularized, features standardized, strength chosen by inner 3-fold CV). Outer **repeated stratified 5-fold CV × 20**, the same splits for every model, so model differences aren't due to luck of the split.
- **Nested models:**
  - M0: age, sex, group.
  - M1: M0 + Simon behaviour (incongruent error rate, RT effect).
  - M2: M1 + Rest E and B coverage.
  - M3: M2 + task features (Simon − Rest E, N2 ΔC, theta ΔE).
  - These were pre-specified. **Primary test = M3 − M2**: do task microstates add beyond rest EEG?
- **Numbers:** AUC 0.723 → 0.719 → 0.707 → 0.696. ΔAUC M3 − M2 = −0.011, 95% CI [−0.051, +0.028] (2,000 subject bootstraps). It includes 0, so there is no gain.
- **Why does AUC go down?** Each layer adds features that carry no new signal. With 135 people, extra features add noise (overfitting), so out-of-sample AUC drops slightly.
- **EEG-only models (figure 6), MoCA:** EEG_LogReg 0.520, EEGNet 0.524 (a compact CNN on raw Simon epochs), LaBraM 0.586 (pretrained EEG transformer, frozen, on 4-s rest windows). All are near chance and below M0.
- **Positive control:** the same EEG separates PD from controls (EEGNet 0.734, EEG_LogReg 0.697). The pipeline works, and the features carry *disease* information but not *cognitive* information.
- Q: *0.72 is decent. Why say "no signal"?* → The 0.72 comes from age, sex and diagnosis. EEG adds nothing to it.
- Q: *Is N = 135 underpowered?* → The CI rules out a large gain (> +0.028), not a small one. We say "no added value detected at this N".
- Q: *Another study on this cohort got 80% accuracy* (Anjum 2024)? → It used a spectral index tuned on this cohort. Cognitive information may need specialized, tuned features. Our pre-specified microstate features and general models didn't find it.
- Q: *Why freeze LaBraM?* → With 135 people fine-tuning would overfit. The frozen probe asks whether general EEG features already contain cognition. Fine-tuning is future work.

## Close

- **One line:** robust, reproducible PD brain-state differences (less E, more B, no conflict C drop), but they track the disease, not cognitive status.
- **Limitations, in order of what judges ask:** task order unknown · levodopa · MoCA is a screen · N = 135 (57 impaired) · EEGNet a single run.
- **Next:** larger pooled cohorts, continuous MoCA, fine-tuning pretrained models, external validation.
