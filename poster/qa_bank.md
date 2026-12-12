# Q&A bank for the poster session (UG5)

Every number below is in `results_summary.md`, so it matches the poster. Each answer is 2–3 sentences you can say from memory. Learn the idea, not the wording. **Every team member should be able to give every answer.**

Drill: one person reads a question, the person named next answers it without looking, and the others check the answer against this sheet. Rotate.

---

## A. Background and question

**1. What is a microstate, in one sentence?**
The scalp's electric field doesn't change smoothly: it holds one of a few fixed patterns for about 100 ms and then jumps to another. We found five of these patterns (A–E) and measure how much of the time each one is active ("coverage").

**2. Why Parkinson's, and why EEG?**
Many people with PD develop cognitive decline, and the usual tools for tracking it are slow or expensive. EEG is cheap and easy to repeat, so if it carried cognitive information it would make a practical screening marker.

**3. What is new here?**
To our knowledge, microstates in PD had not been tested across rest and several tasks with the same maps. They had also not been tested for whether they add cognitive-prediction value beyond simple measures. We did both in one cohort.

**4. What exactly is the research question?**
Do task microstates tell us more about cognitive impairment (MoCA < 26) than resting EEG and behaviour already do? The main test is ΔAUC M3 − M2.

## B. Data and methods

**5. What data did you use?**
A public OpenNeuro dataset (CC0): 100 PD and 49 controls with 64-channel EEG, recorded at rest (eyes open) and during three tasks (Simon, Oddball, Interval Timing), plus a MoCA score. After quality control there are 139 people for the template analyses, 136 for the conflict analysis and 135 for prediction (57 of them with MoCA < 26).

**6. Why were the templates fit on Rest + Simon only?**
Rest and Simon were the paired recordings in the main analysis plan. Fitting on both gives maps that work for rest and for a task. Using one shared set of maps for everyone is what lets us compare tasks and groups directly. We then back-fit the same five maps to all four recordings, including Oddball and Timing.

**7. Why K = 5 when the silhouette prefers K = 4 (0.642 vs 0.500)?**
K = 4 is not stable: its 4th map changes with the sample (D-like in 4 of 10 small subsets, and in Rest-only and Simon-only fits). It always loses a state, either D merged into C or E missing. K = 5 recovers D and E in every subset from n = 90, and our E matches the published K = 5 E (Zanesco 2020, |r| = 0.868). So we chose the solution that is stable and matches the literature over the one with the best single score.

**8. Are the embeddings in 3b evidence that the clusters are real?**
No. They are in-sample (the same maps the clustering was fit on) and only an illustration. Distances in UMAP and t-SNE are not meaningful. The real evidence is the subset stability in 3c and the match to published maps.

**9. What is "coverage" and "ΔC"?**
Coverage is the percentage of time a state is active. ΔC is the probability of state C on conflict (incongruent) trials minus on congruent trials, measured in the N2 window, 200–350 ms after the cue.

## C. Finding 1: state E

**10. What is the main result in section 4?**
E coverage is higher in every task than at rest (Simon +1.80, Oddball +2.73, Timing +1.73 pp). People with PD have less E in every task (−4.03, −6.16, −3.73 pp) and more B (Simon +3.83, Oddball +3.10 pp; Timing is in the same direction but not significant, q 0.054).

**11. What does state E mean? Is it an attention state?**
We don't assign a function from our data. Since E goes up whenever people do a task, it is *consistent with* task engagement, but that is an interpretation, not something we tested. What we can say is that it matches the published K = 5 E map.

**12. Could the rest–task difference just be time in the session (fatigue, order)?**
Possibly. The task order isn't documented and the rest recording has no timestamp, which is why we say "between rest and task" and list it as a limitation. The PD − control differences are within each task, so the order issue doesn't affect them.

**13. Does it depend on choosing K = 5?**
With K = 4, the map that stands for E ("Central", |r| 0.986 with E) shows the same directions in all three tasks. That check is descriptive only, with no tests.

## D. Finding 2: conflict and state C

**14. What is the N2 result?**
On conflict trials, controls show less state C in the N2 window (−1.96 pp), but PD don't (+0.44 pp). The group difference is +2.46 pp, p_FWER = 0.004, adjusted for age and sex.

**14b. Why do you call 200–350 ms the "N2 window"?**
The window and its name come from the course Dataset Guide (p. 9, Simon "What to expect in the EEG" table). It lists the N2 as the fronto-central conflict signature of this task at 200–350 ms, typically larger for incongruent trials, which matches the ERP literature (Folstein & Van Petten, 2008). We fixed the window in `config.yaml` before computing any condition result. The name is only a label for the time window: we measure microstate C there, not N2 amplitude. The later 400–750 ms window is named after midfrontal theta (same table), so the two windows contrast detecting conflict with resolving it.
*If asked "did you see an N2 in your data?":* No, we didn't check our own ERP. The guide's own Cz grand average (Figure 2) shows the conditions separating only from about 300 ms, with the largest difference near 550 ms. So the window rests on the literature, and our result is a group difference in state C within a window set in advance, not an N2 amplitude effect.

**15. What is Freedman–Lane, and why take the maximum over 6 tests?**
It is a permutation test that adjusts for covariates (age, sex) by permuting residuals, so it doesn't assume normal data. We tested 6 related effects. Comparing each one to the maximum statistic across all 6 in each permutation corrects for multiple testing (family-wise error).

**16. Could blinks or other artifacts explain it?**
We checked (robustness table). Removing state E: +2.43 pp, p_FWER 0.0024. Excluding recordings where no eye component was removed: +2.47 pp, q 0.010. Adjusting for alpha and aperiodic EEG: +2.70 pp, q 0.0068. All three hold. To be honest about it, two of six alternative alpha specifications were borderline (q 0.056–0.064).

**17. How is this different from earlier PD conflict studies?**
Earlier PD conflict EEG work is mostly spectral, i.e. frontal theta power. Ours is a *timed* change in which brain state is active in a specific window. Note that the groups-pooled time course shows C and E effects after the N2 window (348–512 and 464–576 ms). The N2 result is a *group difference*, not a pooled effect.

## E. Finding 3: prediction

**18. What are M0–M3?**
- M0: age, sex and group (PD or control).
- M1: M0 + Simon behaviour (error rate, RT effect).
- M2: M1 + Rest EEG (E and B coverage).
- M3: M2 + task microstates (Simon − Rest E, N2 ΔC, theta ΔE).

Each model adds one layer. M3 − M2 asks whether task microstates add anything beyond resting EEG.

**19. What did you find?**
AUC went *down*, not up: 0.723 → 0.719 → 0.707 → 0.696. The primary test, ΔAUC M3 − M2, is −0.011 with a 95% CI of −0.051 to +0.028, so there's no gain. We used repeated 5-fold cross-validation (×20) with the same splits for every model.

**20. Isn't 0.72 good? Why say "no signal"?**
That 0.72 comes from age, sex and diagnosis (M0), not from EEG. Every EEG model on its own is near chance for MoCA (EEG_LogReg 0.520, EEGNet 0.524, LaBraM 0.586). The EEG adds nothing to the baseline.

**21. Why does EEG detect PD but not cognition?**
The same EEG features separate PD from controls (EEGNet 0.734, EEG_LogReg 0.697). So the pipeline works and the features carry disease information. Within this cohort, the differences we measure track the disease, not cognitive status. Other possible reasons: MoCA < 26 is a coarse screen, and the sample is small.

**22. Is N = 135 enough? Could you be missing a real effect?**
That's a fair concern, and it is a limitation. The CI for the main test, −0.051 to +0.028, rules out a large gain but not a small one. So we say "no added value detected at this sample size", not "proved there is none".

**23. Why also try EEGNet and LaBraM?**
To rule out the idea that our hand-made features simply missed the signal. A CNN trained on raw EEG (EEGNet) and a pretrained EEG foundation model (LaBraM, frozen) also didn't beat age, sex and diagnosis for MoCA. That makes the null result much stronger.

**24. Why is LaBraM frozen and not fine-tuned?**
With 135 people, fine-tuning a large model would mostly overfit. A frozen probe asks a cleaner question: do general-purpose EEG features already contain cognitive information? Fine-tuning is listed as future work.

## F. Limitations and next steps

**25. What are the main limitations?**
Task order is partly unknown. Patients were on levodopa. MoCA < 26 is a screen, not a diagnosis. N = 135 (57 below the cutoff). EEGNet was a single 5-fold run.

**26. What would you do next?**
Use larger pooled cohorts and continuous MoCA instead of a cutoff. Fine-tune pretrained EEG models. Validate on an independent external dataset.

**27. What is the one take-home message?**
In PD, EEG brain-state dynamics differ robustly from controls, across rest and three tasks. But they track the disease, not cognitive impairment: no model we tried beats age, sex and diagnosis.

---

## Traps to avoid
- Don't call Timing B "significant" (q 0.054). Say "same direction".
- Don't say E "is" attention. Say "consistent with task engagement".
- Don't say "C is suppressed 200–350 ms" as a pooled effect. Say "controls show lower C in the N2 window; PD don't".
- Don't say EEG "can't" predict cognition. Say "didn't add value in this cohort, at N = 135".
- If you don't know, say so and point to the teammate or to the limitation. Don't guess a number.
