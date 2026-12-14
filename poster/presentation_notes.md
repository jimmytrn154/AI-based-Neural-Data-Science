# UG5 presentation notes

[Official poster](UG5%20Poster%20Official.pdf) · [Cue card](cue_card.md) · [Detailed results](results_summary.md) · [Q&A bank](qa_bank.md)

**Main takeaway.** People with Parkinson’s disease (PD) showed consistent differences in EEG brain states. In this sample, adding EEG features did not improve prediction of a low cognitive screening score beyond age, sex and PD diagnosis.

Use the **bold questions** for rehearsal. Blockquotes preserve the suggested spoken answers from our discussion. The surrounding notes give the evidence, caveats and clarifications.

## What is the project about, and what are the current results?

An EEG microstate is a recurring pattern of electrical activity across the scalp. We identified five patterns, A–E, using resting and Simon EEG together. We then assigned each moment of EEG to the closest pattern across rest, Simon, Oddball and Interval Timing. **Coverage** is the percentage of time assigned to a pattern.

| Sample | Participants | Why the number changes |
|---|---:|---|
| Iowa dataset | 149 | 100 with PD and 49 controls |
| Rest and Simon comparison | 139 | Both recordings available and usable after exclusions |
| Simon conflict analysis | 136 | 89 with PD and 47 controls, with sufficient valid trials and covariates |
| Prediction | 135 | 88 with PD and 47 controls, 57 with MoCA below 26 |
| Spectral comparison | 110 | Additional resting EEG quality checks |

The Simon-only conflict analysis can include someone whose resting recording failed quality checks. Its 136 participants differ slightly from the 136 in the paired recording flow.

**What did Sections 4 and 5 find, in everyday language?**

- **Section 4** asks what happens over a whole task. People spent more time in state E during each of three tasks than at rest. People with PD spent less time in E than controls during all three tasks.
- **Section 5** zooms in on the first fraction of a second after a conflicting cue. Controls briefly spent less time in C on conflict trials. The PD group showed no clear reduction.
- **Section 6** asks whether these patterns help predict who scores below 26 on the Montreal Cognitive Assessment (MoCA). We detected no added value. This was a screening outcome measured at one point in time. We did not follow cognitive decline over time.

## Section 3 — Why five states?

![The fourth map at K = 4 and recovery of D and E at K = 5](figures/print/fig_subset_stability.png)

### What does “subjects per subset” mean?

Imagine repeating the experiment with different groups of volunteers. At each size (15, 30, 60, 90 and 120), we drew 10 random groups with approximately the same PD/control proportions. We used the same draws for both K values and all recording conditions. We repeated group clustering using saved individual maps.

- **Solid circles** represent combined Rest + Simon, **dashed squares** Rest only and **dotted triangles** Simon only.
- **All** is one full fit, with 138 participants for K = 4 and 139 for K = 5. The combined K = 5 fit matches itself exactly by construction.

### How do I read the two plots?

**Left — Which pattern gets the fourth slot?** After matching A, B and C, we ask whether the remaining map looks more like D or E. Read either vertical scale. At 15 subjects, the solid line reads 60% E-like on the left and 40% D-like on the right. Those are the same ten fits, six E-like and four D-like. Even a weak resemblance can win this comparison.

**Right — How closely do D and E resemble the full-sample maps?** Pink is D and purple is E. The vertical axis gives the median absolute spatial correlation across subsets. A value of 1 means the same shape, allowing a polarity reversal. The shaded bands show the middle half of the combined fits. The dashed horizontal line marks the recovery threshold of 0.90.

| Subjects per subset | K = 4 fourth map E-like | K = 5 median D / E similarity | K = 5 fits reaching 0.90 for D / E |
|---:|---:|---:|---:|
| 15 | 6/10 | 0.971 / 0.943 | 8/10 and 7/10 |
| 30 | 7/10 | 0.976 / 0.951 | 8/10 and 8/10 |
| 60 | 9/10 | 0.987 / 0.995 | 9/10 and 10/10 |
| 90 | 10/10 | 0.996 / 0.993 | 10/10 and 10/10 |
| 120 | 10/10 | 0.996 / 0.999 | 10/10 and 10/10 |

These are combined Rest + Simon results. The [underlying counts](../results/k_validation/subset_stability_summary.csv) establish recovery in every draw from 90 onward. A median above 0.90 alone cannot establish that.

### How should I explain the two figures on the official poster?

> “Although K = 4 achieved a higher silhouette score, we wanted to investigate whether it consistently preserved the brain states relevant to our research. Therefore, we conducted two complementary subset analyses.”

**Point to the left panel.**

> “The left figure examines the identity of the fourth map when we use K = 4. We repeatedly sampled different numbers of participants and classified the fourth map according to whether it resembled D or E.
>
> The two vertical axes are reversed because these are complementary percentages. For example, with 15 participants using combined Rest and Simon data, 60% of subsets produced an E-like map, while 40% produced a D-like map.
>
> As the sample size increases, the combined solution consistently selects E. However, Rest-only and Simon-only solutions favor D at the full sample size. This demonstrates that the identity of the fourth map depends on the recording conditions.”

**Point to the right panel.**

> “The right figure asks a different question. Once we allow five states, how reproducibly can we recover both D and E?
>
> Here, the vertical axis represents spatial correlation with the full-dataset reference maps. As the sample size increases, both correlations approach one, and the variability decreases. From 90 participants onward, both states exceed our recovery threshold in every combined subset.”

**Acknowledge the limitation.**

> “These two figures use different metrics, so they do not provide a direct quantitative comparison of clustering stability. However, together they show that K = 4 forces a trade-off between D and E, while K = 5 allows us to reproducibly distinguish both states. This motivated our choice of K = 5.”

### Professor questions about comparability

**Why are you comparing two figures with different Y-axes?**

> “The figures address two complementary questions. The first evaluates map identity under K = 4, and the second evaluates map reproducibility under K = 5. We acknowledge that a common stability metric would allow a more direct comparison.”

**Isn't K = 4 also stable after 90 participants?**

> “Yes, for the combined Rest and Simon data, K = 4 consistently selects E from 90 participants onward. However, it still loses D as a separate state, and the selected map changes when we use Rest or Simon independently. Our concern is primarily the preservation of distinct states across conditions.”

**Why did you choose K = 5 if K = 4 has a better silhouette score?**

The silhouette scores were 0.642 for K = 4 and 0.500 for K = 5. E had the lowest individual silhouette (0.213).

> “Silhouette measures cluster separation, which is one criterion for model selection. We also considered reproducibility, preservation of distinct topographies, and agreement with published normative maps. K = 5 offered a better balance for our research objectives.”

**Doesn't using K = 5 as the reference favor K = 5?**

> “Yes, that is a limitation. The analysis evaluates whether the five-state structure can be recovered across subsets. It does not independently establish that five is the optimal number of clusters. A stronger comparison would evaluate each K against its own reference using identical stability metrics.”

**How would you improve this analysis in future work?**

> “We would apply the same template-matching stability metric to every candidate K, using each solution's own reference maps, and compare their reproducibility across independent subsets or external datasets.”

### What does the Zanesco 2020 claim mean?

[Zanesco et al. (2020)](https://pubmed.ncbi.nlm.nih.gov/32062082/) identified five scalp patterns in 374 resting EEG recordings from 187 people. **Our team calculated 0.868** by comparing voltage patterns across 59 electrodes shared between studies. We used absolute Pearson correlation because reversing the polarity preserves microstate shape.

| Our map | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| Similarity to corresponding Zanesco map | 0.969 | 0.972 | 0.974 | 0.937 | 0.868 |

> “Finally, we wanted to investigate whether state E was simply an artifact of increasing the number of clusters. We compared our templates with those published by Zanesco and colleagues in 2020, who independently identified five microstates in 187 participants. Our state E showed a strong spatial correlation of 0.868 with their state E across 59 common electrodes. Its second-closest match was only 0.431. This provides independent support for retaining E as a distinct topography in our five-state solution.”

**Why accept 0.868 when our threshold is 0.9?**

> “The 0.9 threshold was defined for internal subset recovery, where we use the same dataset, electrode montage and processing pipeline. The Zanesco comparison involves an independent dataset with different participants and recording conditions. Therefore, we report 0.868 as strong external spatial similarity, while acknowledging that it falls below our internal recovery threshold.”

**Did all previous studies reproduce our E?** Of 12 reference sets, six included an E. In three of those six, E was the closest match. The Zanesco 2020 correlations were 0.815 for Rest alone and 0.905 for Simon alone. The [reference comparison](../P2_1/README.md) shows why matching letters alone are insufficient.

**Does Zanesco prove that K = 5 is optimal?**

> “No. Zanesco provides independent evidence that a similar fifth topography exists. It supports our decision to retain E but does not establish that five is the universally optimal number of microstates.”

**Does similar shape establish the same function?** No. The scalp maps alone cannot establish identical neural sources or cognitive roles. The 2020 comparison supports spatial resemblance. The attention hypothesis comes from separate work.

## Section 4 — Finding 1, state E across tasks

![Coverage differences across all five states for Simon, Oddball and Timing](figures/print/fig_E_across_tasks.png)

### What does one participant contribute?

Imagine a participant who completed eyes-open rest, Simon (respond to color), Oddball (notice unusual cues) and Interval Timing (estimate time). We use the same five scalp maps to label their EEG across conditions. For each recording, **E coverage = time assigned to E ÷ total usable time × 100**. This lets us compare recordings of different lengths.

If 20 of every 100 usable seconds at rest and 22 of every 100 seconds during Simon are assigned to E, the participant contributes **22% − 20% = +2 percentage points** to the left panel. This is an illustration. We repeat the calculation separately for each task. Participants need usable data for the comparison in question, so the sample can vary by task.

### How do I read the two panels?

| Feature | Left panel, Task − Rest | Right panel, PD − control |
|---|---|---|
| Question | Does the same person spend more time in a state during the task than at rest? | During the same task, does the PD group spend more time in a state than controls? |
| One marker | Average within-person difference across participants in both groups | Group difference in task coverage adjusted for age and sex |
| Above zero | Higher during the task | Higher in PD |
| Below zero | Lower during the task | Lower in PD |

- **Horizontal axis** shows states A–E. Find purple E on the far right of each panel. The two vertical scales differ, so read the numbers from each axis.
- **Circles** represent Simon (139 participants), **squares** Oddball (142) and **triangles** Timing (136). Each marker summarizes a sample. In Section 5 the small dots represent individual people.
- **Vertical bars** show 95% confidence intervals for the estimates. The horizontal zero line means no difference.
- **Filled markers** have q < 0.05. **Hollow markers** have q ≥ 0.05. We corrected for 10 tests per task, five states in each of two panels, using the Benjamini–Hochberg false discovery rate procedure.

### What do the numbers mean?

**How do I read the group differences?** The first column compares each person’s task and resting coverage. The next two compare PD with controls during the task, adjusting for age and sex. All differences are in percentage points (pp).

| Task | E, task minus rest | E, PD minus controls | B, PD minus controls |
|---|---:|---:|---:|
| Simon | +1.80 | −4.03 | +3.83 |
| Oddball | +2.73 | −6.16 | +3.10 |
| Interval Timing | +1.73 | −3.73 | +2.56 |

The [E results](../results/features/p4a_generalization.csv) survived correction in all three tasks. For B, Timing showed the same direction but missed the corrected threshold (q = 0.054). Recording order is partly unknown, so describe differences between conditions.

**Follow the purple Simon circle.** On the left, +1.80 pp means participants averaged 1.80 points more E during Simon than at rest (95% CI +0.66 to +2.87). On the right, −4.03 pp means the PD group averaged 4.03 points less E than controls during Simon after adjustment (95% CI −6.58 to −1.48). Both can be true.

**How can E be higher during tasks but lower in PD?** Imagine controls at 20% during rest and 22% during Simon, and PD at 16% and 18%. Both groups show +2 pp during Simon, while PD remains 4 pp lower. The right panel compares 18% with 22%. It cannot tell us whether the groups differ in how much they change. Section 5 directly compares two groups’ changes.

**Why is the blue Timing triangle hollow even though its bar is above zero?** The ordinary 95% interval for B is +0.08 to +5.05 pp. The raw p-value is 0.043, but the multiple-test correction gives q = 0.054. Use the fill when deciding which effects survived correction.

**Why highlight E?** All three purple markers are above zero on the left and below zero on the right, and all six are filled. State B has a less consistent group result. In the [analysis code](../scripts/p4a_stats.py), the left panel uses 10,000 paired sign flips and 2,000 bootstrap resamples for the intervals. The right uses regression with age and sex and robust standard errors.

**Walk through the figure aloud.**

> “Start with the purple markers for state E. On the left, we compare each participant with themselves. Across all three tasks, people spent more time in E than at rest. On the right, we compare people with Parkinson’s disease and controls doing the same task. The Parkinson’s group spent about four to six percentage points less time in E across all three tasks. We also saw more B in Parkinson’s during Simon and Oddball. Timing showed the same direction, but the result fell short after correction.”

### How does the team's attention hypothesis fit the evidence?

- **Literature.** The salience network helps prioritize relevant information. [Tarailis et al.](https://pubmed.ncbi.nlm.nih.gov/37162601/) discuss associations with E. [Zanesco et al. on sustained attention](https://link.springer.com/article/10.3758/s13415-026-01478-2) found that C and E dynamics differed between correct and incorrect target detections. These findings motivate a hypothesis. Our E correlated only 0.080 with Custo’s E, so we cannot assign our map to the salience network by its label.
- **Our data.** Simon requires ignoring irrelevant location, Oddball detecting an unusual cue, and Timing estimating intervals. All involve engagement. E coverage was higher during each task, but the Simon analysis also found lower E in PD at rest and no significant task-by-group interaction. Both groups could increase equally from different starting levels. We cannot claim that PD participants recruit E less when a task begins.
- **Clinical relevance.** The change in E did not predict Simon error rate (p = 0.63). A broad MoCA screen covers multiple abilities, and the baseline already includes PD diagnosis. Either could help explain why the group difference added little to prediction. Attention-specific testing, medication controls, follow-up and independent replication would help evaluate clinical usefulness.

**Professor question — What is the clinical significance of microstate E?**

> “Previous literature has associated microstate E with sustained attention and, in some studies, salience-network activity. In our study, E coverage was consistently higher during all three tasks compared with rest, suggesting that it may reflect a general process related to task engagement.
>
> We also observed consistently lower E coverage in Parkinson's patients, which may reflect altered attentional regulation or disease-related brain-state organization.
>
> However, E did not provide additional predictive value for global cognitive impairment measured by MoCA. One possible explanation is that E captures a more specific cognitive process, whereas MoCA measures multiple cognitive domains.
>
> Therefore, we consider E a potential neurophysiological correlate of PD-related dysfunction. Its clinical utility still requires validation using attention-specific assessments and independent cohorts.”

For precision, the primary prediction test added E **together with other task features**. It assessed their joint contribution. The short answer below makes this distinction easier to convey.

**20-second version**

> “Microstate E has been associated with sustained attention and salience processing in previous literature. Its consistent increase across tasks and lower coverage in PD suggest a potential relationship with attentional regulation. However, we found no additional predictive value for MoCA impairment, so its clinical significance remains a hypothesis requiring further validation.”

## Section 5 — What happens during conflict?

### What did participants see? Was it Simon or Oddball?

**Simon only.** Both groups saw colored squares to the left or right of a central fixation point. The color determined the key. Yellow or red meant left. Cyan or blue meant right. The square’s location was irrelevant but could draw the participant toward the wrong key. Oddball tested novelty and contributed to Section 4.

| Square | Screen location | Correct key | Condition |
|---|---|---|---|
| Red | Left | Left | Congruent |
| Red | Right | Left | Incongruent |
| Blue | Right | Right | Congruent |
| Blue | Left | Right | Incongruent |

### Did the same person do both conditions?

**Yes.** The Dataset Guide (pp. 8–9) reports a median of 192 trials per condition, about 384 total before exclusions. We used correct trials with response times of 150–1,500 ms and required at least 40 retained trials per condition.

1. **Within each person**, measure C occupancy for each condition in the same 200–350 ms interval after the square appears. At each time point, calculate the fraction of trials in C, then average across the interval.
2. Subtract congruent occupancy from incongruent occupancy. **ΔC = C on conflict trials − C on matching trials.** This gives one dot per person.
3. **Between groups**, compare those individual differences, adjusting for age and sex.

**Example.** If one person averages 30% C on matching trials and 27% on conflict trials, their dot is at −3 percentage points. The relative decrease would be 10%. The poster uses the absolute difference in percentage points.

The guide reports error rates of 7.4% versus 17.6% in PD and 4.5% versus 8.4% in controls, congruent versus incongruent. These provide behavioral context. The EEG comparison used correct trials and cannot establish that changes in C caused errors.

### How do I read the units, dots and numbers?

![Conflict effect on state C during the N2 window](figures/print/fig_conflict_N2_by_group.png)

- **Horizontal axis** shows ΔC in percentage points. Left of zero means less C during conflict. Right means more. Zero means no change.
- **Small dots** are people. The large circle is the group mean. The horizontal bar is a 95% confidence interval for that mean. Individual participants can fall far outside the bar.
- **N2** labels a time interval 0.20–0.35 seconds after the cue. We measured how often the scalp pattern was C.

| Group | Mean ΔC | 95% confidence interval | Reading |
|---|---:|---:|---|
| Controls, 47 | −1.96 pp | −3.18 to −0.74 | Clear average reduction |
| PD, 89 | +0.44 pp | −0.41 to +1.29 | Includes zero, so no clear change |

**Why +2.46 when 0.44 − (−1.96) = 2.40?** The circles show raw means. The headline gives the age- and sex-adjusted difference in conflict effects. PD participants showed less suppression by 2.46 pp on average. This compares responses to conflict, independent of the groups’ overall C levels.

**What does p_FWER = 0.004 mean?** The test compared groups directly. Across 10,000 Freedman–Lane permutations, we adjusted for age and sex and took the largest absolute test statistic across six comparisons each time. Under the null, about 0.4% of permutations produced a maximum as extreme as the observed N2 C result. This controls the family-wise error rate (FWER). Clinical importance still needs separate evidence.

**Walk through the figure aloud.**

> “Here, we investigated how the brain responds to conflicting information during the Simon task. We measured the difference in microstate C occupancy between incongruent and congruent trials, specifically 200 to 350 milliseconds after stimulus onset.
>
> Each small dot represents one participant, and the larger circles represent group averages with 95% confidence intervals.
>
> Healthy controls showed a significant reduction of 1.96 percentage points in state C, whereas Parkinson's patients showed no clear suppression, with an average change of positive 0.44 percentage points.
>
> After adjusting for age and sex, the group difference was 2.46 percentage points, with a corrected p-value of 0.004. This result remained consistent across three robustness checks, suggesting altered early conflict-related brain-state dynamics in Parkinson's disease.”

### Why only N2 when page 9 of the Dataset Guide lists several signals?

| Guide signal | Timing | Relevance to the analysis |
|---|---|---|
| N2 | 200–350 ms after cue | Early conflict-related period |
| Midfrontal theta, 4–7 Hz | 400–750 ms after cue | Later control processes, overlapping typical keypresses at 500–560 ms |
| Delta, 1–4 Hz | Similar to theta | A different frequency band. Reusing the same interval would give the same occupancy measure. Cz delta power appears separately in Section 6. |
| Error-related negativity (ERN) | Aligned to response | Requires error versus correct trials and alignment to the keypress |

**Professor question — Why did you only investigate N2?**

> “Actually, we predefined two time windows based on the dataset guide, the N2 window at 200–350 milliseconds and the theta window at 400–750 milliseconds. We tested three microstate contrasts in each window and corrected for all six comparisons. Only the conflict-related change in microstate C during the N2 window survived correction, with a corrected p-value of 0.004. Therefore, we highlighted this result on the poster. Delta overlaps with the theta window, while ERN requires a separate response-locked error analysis.”

> “We use N2 and theta as temporal landmarks. We measure microstate occupancy within those windows, not N2 amplitude or theta power.”

### Why only state C?

**Professor question — Why did you only investigate microstate C?**

> “We initially investigated all five microstates. Our exploratory analysis identified a decrease in C and an increase in E during conflict, which motivated further investigation of these two states. When we compared Parkinson's patients with healthy controls, only state C in the N2 window survived multiple-comparison correction across all five states. This finding also survived several robustness checks, which is why we highlighted it on the poster.”

Keep three analyses separate when answering follow-ups.

1. **Groups pooled**, 137 people. Conflict trials showed lower C at 348–512 ms and higher E at 464–576 ms. These later effects address what happens on average across participants.
2. **Broader group comparison**, five states across three windows. Only N2 ΔC survived correction across 15 tests (FDR q = 0.013).
3. **Poster group comparison**, 136 people. The [six focused tests](../P2_4_bohyeon/results/p2_4_permutation_tests.csv) used a different correction. Report **p_FWER = 0.004** for the poster.

| Measure | N2 adjusted difference | Corrected p | Theta adjusted difference | Corrected p |
|---|---:|---:|---:|---:|
| ΔC | +2.46 pp | **0.0041** | −0.17 pp | 0.9955 |
| ΔE | −0.43 pp | 0.9362 | −1.35 pp | 0.0866 |
| ΔE − ΔC | −2.90 pp | 0.0536 | −1.17 pp | 0.6570 |

A significant N2 result and a nonsignificant theta result alone cannot establish that the windows differ. That requires a direct interaction test.

### What do the three robustness checks mean?

| Alternative analysis | Adjusted difference | Significance | Concern addressed |
|---|---:|---:|---|
| Reassign EEG using A–D only | +2.43 pp | p_FWER = 0.0024 | Could E be taking time away from C? |
| Exclude nine Simon recordings | +2.47 pp | q = 0.010 | Could eye activity explain the result? |
| Adjust for alpha and aperiodic activity | +2.70 pp | q = 0.0068 | Could background spectral differences explain it? |

The estimates remained close to +2.46 pp. Here q indicates false discovery rate correction. Two of six alternative alpha-adjusted specifications were borderline (q = 0.056 and 0.064). Limit the robustness claim to the checks shown.

## Section 6 — Prediction

### Did EEG improve prediction of MoCA below 26?

AUC measures how often the model ranks a randomly chosen person below the cutoff as higher risk than someone at or above it. Chance is 0.5. The [primary models](../results/features/phase3_model_comparison.csv) used the same five folds repeated 20 times. The AUCs below use each person’s averaged out-of-fold predictions.

| Model | Inputs added at this step | AUC |
|---|---|---:|
| M0 | Age, sex, PD diagnosis | 0.723 |
| M1 | Simon error rate and reaction-time effect | 0.719 |
| M2 | Resting E and B coverage | 0.707 |
| M3 | Simon minus Rest E, N2 ΔC and theta ΔE | 0.696 |

**Primary result.** M3 minus M2 gave ΔAUC = −0.011, with a 95% confidence interval from −0.051 to +0.028. The interval includes zero. We found no added predictive value and cannot exclude a small gain. Within PD alone, the descriptive estimate was −0.031 (−0.097 to +0.037).

### What is the spectral model?

An exploratory L2-regularized logistic regression uses four measurements from the resting EEG power spectrum.

| Feature | Intuitive meaning |
|---|---|
| Alpha peak frequency | Where the dominant alpha rhythm peaks, in Hz |
| Alpha peak height | How far that peak rises above the background |
| Aperiodic exponent | How steeply background power declines with frequency |
| Aperiodic offset | Overall level of background power |

Missing alpha frequencies were filled using the training fold’s median. The features were standardized within folds. Only 110 people passed spectral quality checks, so the baseline was refitted on those same people.

| Target, v2 repeat 1 | Spectral alone | Baseline | Baseline + spectral |
|---|---:|---:|---:|
| MoCA below 26 | 0.365 | 0.672 | 0.646 |
| PD versus control | 0.584 | 0.605 | 0.652 |

For MoCA, adding spectral features changed AUC by −0.026 (95% CI −0.093 to +0.035). The below-chance standalone result does not establish an inverse biological relationship. The [analysis notes](results_summary.md) discuss possible cross-validation bias with weak features.

**How to explain it aloud**

> “The spectral model is a conventional machine learning baseline using four resting EEG features describing alpha oscillations and aperiodic background activity. We included it to investigate whether frequency-domain information could capture cognitive impairment that microstates might miss. However, it also failed to improve prediction beyond demographic and diagnostic information.”

### Which model numbers should I remember?

The [matched v2 comparison](../results/exploratory/model_comparison_matched.csv) uses the first five-fold repeat for the poster. For Simon EEG alone, PD classification AUC was 0.741 for microstates, 0.806 for EEGNet and 0.749 for the frozen LaBraM model. Cz delta is a separate task-related power measure. The PD baseline uses age and sex, since diagnosis is the prediction target.

Older notes quote EEGNet AUCs of 0.734 for PD and 0.524 for MoCA. The [updated Simon EEGNet results](../results/exploratory/mc_prespecified_delta.csv) are **0.806 for PD and 0.597 for MoCA**. EEGNet had one five-fold run. The primary M0–M3 comparison above uses 20 repeats. Keep the two evaluation summaries separate.

## Last-minute rehearsal

| If asked about… | Remember… |
|---|---|
| K = 5 | The left figure asks which map survives. The right asks how closely both maps match. |
| Zanesco | 59 shared electrodes, E correlation 0.868, next closest 0.431. |
| Clinical significance | Attention is a hypothesis. Clinical usefulness remains unproven. |
| Section 5 | One person, two conditions, one dot. Controls −1.96 pp, PD +0.44 pp, adjusted difference +2.46 pp, corrected p = 0.004. |
| Prediction | Task features added no detectable MoCA benefit beyond behavior, resting EEG and baseline characteristics. |
