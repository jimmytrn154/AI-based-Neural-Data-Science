# Novelty, contributions, limitations

Text agreed Dec 5 (two wording changes: contribution 1, "lower C occupancy … in the N2 window"; contribution 2, "Finding 1 also holds descriptively with K = 4"). Later on Dec 5, after the professor's feedback on the research question: "rises from Rest" → "is higher than at Rest", and the limitation states what is known about the recording order (`README.md` → Order of recordings).

Contributions (to our knowledge, not previously examined with microstates in PD):
1. Temporal specificity: healthy controls show lower C occupancy on conflict trials
   in the N2 window (200-350 ms); PD patients do not (permutation p_FWER = 0.004,
   pre-specified N2 window). Prior conflict-EEG work in PD has focused on spectral
   (theta/delta) power.
2. Cross-task consistency: with one shared set of templates across Rest, Simon,
   Oddball and Interval Timing, E coverage is higher than at Rest in every task, PD show
   lower E in every task and more B during tasks (Simon, Oddball; same direction in
   Timing). Finding 1 also holds descriptively with K = 4. Same cohort, so cross-task consistency, not external
   validation.
3. Association vs prediction: neither engineered microstate features (pre-specified
   nested models) nor an end-to-end CNN (EEGNet) predicted cognitive impairment
   (MoCA < 26) beyond demographics, diagnosis, behavior and resting EEG, although
   EEGNet detected PD diagnosis (positive control).
One-sentence version: Using shared microstate templates across rest and three tasks,
we show which brain-state differences in PD are time-specific (conflict-related C
suppression), which are consistent across tasks (higher E during tasks than at rest,
lower E in PD), and that none adds predictive value for cognitive impairment beyond simpler
measures.
Limitations: Rest-task recording order not documented (Simon preceded Oddball the
same day; Rest time unknown), so rest-task differences may include time-in-session
effects; PD on usual levodopa; MoCA < 26 is a screen;
N = 135 limits prediction; EEGNet trained from scratch, single 5-fold repeat.
Future work: linear probe / fine-tuning of pretrained EEG foundation models; larger
or pooled cohorts; continuous MoCA target; subject-level deep models.

## References to cite

TODO (Minseo): add the reference list. Do not add references that have not been checked.

Claims above that need a citation:

- [ ] Microstates in PD not previously examined for conflict timing / cross-task consistency ("to our knowledge"): TODO
- [ ] Prior conflict-EEG work in PD focused on spectral (theta/delta) power: TODO
- [ ] Normative template set used for the E comparison: **Zanesco 2020** (K = 5; our E vs. their E |r| = 0.868). Do not cite Zanesco 2021a (a meditation paper, not the template source we need). Full reference: TODO
- [ ] EEGNet: TODO
- [ ] Dataset (public CC0 PD cohort with Rest, Simon, Oddball, Interval Timing): TODO
- [ ] MoCA and the < 26 cutoff: TODO
- [ ] Microstate method (modified k-means, back-fitting, GEV): TODO
