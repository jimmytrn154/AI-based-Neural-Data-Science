# P2.8 Rest alpha control results

- Seonwoo Kim | 18 November 2026
- GitHub reference version: [`c38656534e92`](https://github.com/jimmytrn154/AI-based-Neural-Data-Science/commit/c38656534e922c6bf732809069d691c2c60efe9e)

## Figure 1 Rest spectral parameterization

- Alpha peaks and the aperiodic background were separated in continuous Rest EEG from 149 participants. A total of 121 participants passed the spectral quality criteria. These covariates were then used to examine whether the existing microstate findings were retained.

- (a) shows median posterior PSDs and interquartile ranges for 40 Control and 81 PD participants who passed quality checks. The shaded areas are not confidence intervals. (b) shows the observed spectrum, full fit, and aperiodic background for sub-P091.
- In (c) and (d), points represent individuals, thick vertical lines show interquartile ranges, and black horizontal lines show medians. Group comparisons in this figure are descriptive and are not adjusted for age or sex.
- Linear PSDs were averaged across P3, Pz, P4, O1, Oz, and O2. Median Welch estimation used 4-second Hamming windows with 50% overlap; FOOOF 1.1.1 fitted 2–40 Hz. No additional 2–20 Hz filter was applied.
- Alpha is the strongest fitted peak with a center frequency of 8–13 Hz. Its height is measured in log10 units above the aperiodic background and differs from raw band power. If no peak is detected, height and presence are set to zero, while center frequency and bandwidth remain missing.

| Measure | Value |
| --- | --- |
| Input / retained | 149 / 121 |
| Median R² in retained sample | 0.9825 |
| Median error in retained sample | 0.0462 log10 |
| Alpha detected / not detected | 104 / 17 |


- Quality criteria were R² ≥ 0.90 and mean absolute error ≤ 0.15 log10 units. Twenty-eight participants failed the R² criterion. These are operational analysis thresholds, not clinical classifications. Alpha was detected in 104 of the 121 retained participants.
- The example participant was selected automatically as the case closest to the medians of alpha frequency, height, and R² among retained participants with detected alpha. This figure alone does not establish a group difference in alpha or a causal relationship.

- Sources: `p2_8_rest_spectral.csv; rest_spectral_models.npz; figure_audit.json`

## Figure 2 Spectral adjustment of conflict contrasts

- In the same 111 participants, the PD-minus-Control difference in N2 ΔC remains significant after adjustment for Rest alpha and aperiodic features. The other five group contrasts are not significant after BH correction across the six tests.

- ΔC and ΔE are incongruent-minus-congruent differences in state probability within each time window. D = ΔE − ΔC contrasts the two condition responses and is distinct from microstate D. The horizontal axis shows the PD-minus-Control difference in each measure, in percentage points.
- Gray denotes adjustment for age and sex; teal additionally includes Rest alpha peak height, aperiodic exponent, and offset. Lines are pointwise 95% confidence intervals, not intervals corrected for multiple comparisons.
- The primary sample comprises 39 Control and 72 PD participants. Existing conflict.csv measures use the N2 window of 200–350 ms and theta window of 400–750 ms. Models use OLS with HC3 standard errors and BH correction across the six group contrasts.

| Contrast | Adjusted estimate [95% CI], pp | BH q |
| --- | --- | --- |
| N2 ΔC | +2.705 [+1.076, +4.334] | 0.0068 |
| N2 ΔE | -0.436 [-1.897, +1.025] | 0.6705 |
| N2 D | -3.141 [-5.742, -0.539] | 0.0539 |
| Theta ΔC | +0.002 [-1.179, +1.183] | 0.9974 |
| Theta ΔE | -1.440 [-2.765, -0.115] | 0.0664 |
| Theta D | -1.442 [-3.587, +0.703] | 0.2816 |


- N2 D and theta ΔE were significant in the original 136 participants, but their q-values were already .0666 and .0852 in the restricted sample of 111 before spectral adjustment. Their subsequent nonsignificance therefore cannot be attributed to disappearance of the effects after alpha control.
- A positive N2 ΔC group coefficient means that the incongruent-minus-congruent response of C is more positive in PD than in Control. It does not mean that C increased in every PD participant. The C window-by-group interaction also remains significant in the separate three-test family (q = .0031).

- Sources: `p2_8_alpha_control_tests.csv; p2_8_model_comparison.csv; conflict.csv`

## Figure 3 C and E coverage at Rest and during the task

- After spectral adjustment, E coverage at Rest is estimated to be lower in PD. A decrease in C and increase in E from Rest to Simon are also observed with the original microstate data. However, unchanged mean differences after adjustment do not by themselves establish independence from alpha.

- (a) shows Simon-minus-Rest coverage changes in the same 114 participants. (b) shows the PD-minus-Control difference at Rest in the same 113 participants. Points are estimates and lines are pointwise 95% confidence intervals. The panels address different comparisons.
- Gray represents models before spectral adjustment and teal represents models including alpha height, aperiodic exponent, and offset. The baseline model in (b) also adjusts for age and sex. Significance is assessed using BH q-values within each family of 20 metric-by-state tests.
- (a) uses OLS with HC3 standard errors for individual change scores. Because covariates are centered at their sample means, the intercept equals the observed mean both before and after adjustment. (b) uses a participant random-intercept mixed model and includes spectral-feature-by-task interactions.

| Comparison | Adjusted estimate [95% CI], pp | BH q |
| --- | --- | --- |
| Simon−Rest C | -3.738 [-6.196, -1.280] | 0.0115 |
| Simon−Rest E | +2.090 [+1.005, +3.175] | 0.0016 |
| Rest group C | +1.820 [-3.385, +7.025] | 0.5801 |
| Rest group E | -3.932 [-6.376, -1.488] | 0.0081 |


- The PD-minus-Control difference in Rest E changes from −3.345 to −3.932 pp, with q moving from .0770 to .0081. This is consistent in direction with the significant finding in the original full sample, but the baseline model restricted to the current sample had q > .05.
- An additional joint P2.7 analysis uses blink-cleaned Rest microstate measures. The E increase of +1.950 pp remains significant (q = .0059), whereas the C decrease of −2.991 pp is not significant after correction (q = .0657). The spectra themselves were not recomputed with the P2.7 blink masks.

- Sources: `p2_8_alpha_control_tests.csv; p2_8_blink_joint_tests.csv; microstates_task.csv`

## Figure 4 Sensitivity to analysis choices

- N2 ΔC is significant in the primary analysis and several alternatives, but not in every specification. Theta ΔE is more sensitive to analysis choices. Selecting only one specification would not justify a general claim of robustness.

- Each row changes spectral estimation or inclusion criteria; the number at the end of the row label is the participant count. Points and lines show adjusted PD-minus-Control differences and pointwise 95% confidence intervals. Filled points indicate BH q < .05 and open points indicate q ≥ .05.
- The left panel shows N2 ΔC and the right panel shows theta ΔE. Teal on the left and coral on the right distinguish the two outcomes. Baseline and adjusted models use the same people within each specification, but samples differ between specifications.
- Pz uses one electrode and Global averages all 64 channels. Posterior mean replaces median Welch with mean Welch. All finite fits relaxes the R² and error thresholds. Alpha detected + CF restricts the sample to detected alpha and additionally adjusts for center frequency.
- Rest ICA removed excludes records with zero ICA components removed in the source preprocessing. This differs from the P2.7 exclusion rule for Simon recordings and does not guarantee removal of all blinks. BH correction is applied separately to the six group contrasts in each specification.

| Specification | N | N2 ΔC q | Theta ΔE q |
| --- | --- | --- | --- |
| Posterior median | 111 | 0.0068 | 0.0664 |
| Pz median | 127 | 0.0017 | 0.0493 |
| Global median | 113 | 0.0642 | 0.2620 |
| Posterior mean | 117 | 0.0224 | 0.0975 |
| All finite fits | 136 | 0.0041 | 0.0331 |
| Alpha detected + CF | 96 | 0.0492 | 0.4371 |
| Rest ICA removed | 87 | 0.0562 | 0.1944 |


- N2 ΔC is not significant after correction for Global (q = .0642) or the Rest ICA exclusion (q = .0562). Theta ΔE reaches q < .05 only for Pz and All finite fits. These comparisons combine effects of electrode choice and sample composition.
- In leave-one-participant-out primary analyses, N2 ΔC q-values range from .0020 to .0141. N2 D and theta ΔE cross the .05 threshold depending on the omitted participant. This diagnostic does not replace the P2.4 permutation tests.

- Sources: `p2_8_alpha_control_tests.csv; p2_8_sample_flow.csv; p2_8_leave_one_out.csv`

## Analysis scope

- Analyses cover all 20 RQ1 metric-by-state combinations, group differences at Rest, six B8 group contrasts, and three window interactions. Complete results are retained in the tables; figures highlight C/E and the central conflict contrasts.
- These results do not constitute a rerun of P2.3 transitions, RQ3 behavioral/clinical associations, or the full time-resolved cluster tests. P2.4 permutation testing and final novelty assessment remain separate tasks.
- The joint P2.7 analysis is a supplementary check added after the primary results were inspected. Primary settings are preserved in 02_code/analysis_plan.json; the plan was not externally preregistered.
- Retention of significance after adjustment does not prove absence of causal alpha effects or a unique functional role for microstate E. Nonsignificance likewise does not establish absence of an effect or equivalence.

## Sources

- [TEAM_TASKS.md](https://github.com/jimmytrn154/AI-based-Neural-Data-Science/blob/c38656534e922c6bf732809069d691c2c60efe9e/docs/TEAM_TASKS.md)
- [Continuous Rest EEG](https://drive.google.com/drive/folders/1AgnzLPj-BgZIj9L_fuL0pCR8DbY85KKA)
- [Dataset guide](https://drive.google.com/file/d/1pfGno8F_wJTcKJp5Tp809EF2vOtvdbKR/view)
- [FOOOF documentation](https://fooof-tools.github.io/fooof/)
- [Donoghue et al. 2020](https://doi.org/10.1038/s41593-020-00744-x)