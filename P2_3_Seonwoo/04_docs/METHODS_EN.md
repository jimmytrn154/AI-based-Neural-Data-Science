# P2.3 methods — version 1.0, 18 November 2026

## Scope and data

- Question: do direct C→E and E→C transitions differ between correct incongruent and congruent Simon trials, beyond state occurrence counts?
- Use all 137 participants and 43,988 retained trials from the two completed handoff archives. Preserve the original trial selection, K=5 labels, filtering, resampling and smoothing. No EEG reprocessing or new templates.
- The included 137 label-only NPZs preserve every retained array exactly, including all 875 full-epoch labels per trial. GFP and template-correlation arrays are omitted because P2.3 does not use them. Source NPZ hashes and preserved-array hashes are included.
- Windows: N2 200–350 ms (samples 200–348, 38 samples) and theta 400–750 ms (400–748, 88 samples). These are window names, not ERP amplitude or spectral-power measures.
- The task scope follows TEAM_TASKS.md. The specific null, estimands and test families were fixed in `analysis_plan.json` before this run's inferential results. This is not preregistration or a claim of prior team approval.

## Observed transitions

Count different adjacent valid labels within a single trial and window. Never join trials, skip across unlabeled samples, or count self transitions. Sum trial counts within subject/condition/window before calculating ratios. Each subject receives equal weight in group summaries.

## Exact occurrence-preserving expectation

Within each contiguous valid block of each trial-window, compress consecutive identical labels into runs. Condition on the five observed run counts. Give equal weight to every distinct run-state ordering with no equal adjacent states. Compute its expected transition counts exactly with dynamic programming, then sum expectations across blocks and trials.

This preserves each block's run counts and number of non-self transitions. Original state-specific run lengths can be reassigned to the permuted tokens, preserving duration multisets, time coverage and total block duration. Lengths do not enter the transition-count expectation. First and last labels are not fixed: stimulus-locked order and positions are deliberately disrupted. Reversal symmetry implies equal expected C→E and E→C counts, not equal observed counts.

For a remaining count vector c and previous state p, the recurrence sums over every available j≠p. If Z is the number of valid completions and W is their summed edge-count matrix:

```text
Z(c,p) = sum_j Z(c-e_j,j)
W(c,p) = sum_j [W(c-e_j,j) + Z(c-e_j,j) * edge(p,j)]
Z(0,p) = 1; W(0,p) = 0; the initial p=-1 contributes no edge
Expected counts = W(c,-1) / Z(c,-1)
```

This custom conditional expectation is not claimed to equal the default pycrostates expected-transition implementation. It retains finite trial-window boundaries and run counts explicitly.

## Estimands and tests

Primary: `excess_share_ij=(observed_ij−expected_ij)/all_nonself_transitions`. Compare incongruent minus congruent for C→E and E→C in both windows: four tests, N=137. This denominator is all transitions, not outgoing transitions from one state. A zero C/E event count can be valid when the total denominator is positive.

Secondary: outgoing C→E and E→C probabilities; net directional share `(N_CE−N_EC)/N_all`; and A/B/C/D shares among known entries to E. Seven metrics × two windows = 14 tests. Use one fixed complete-case sample of 134; exclude sub-C029, sub-P064 and sub-P068 only from this family because an N2 E-entry/outgoing denominator is zero. Keep all three in the inputs and primary analysis. No demographic exclusions or clinical/group models are used.

The full E-origin table also counts window-initial E runs and E runs after unlabeled samples. Their preceding state is not observable inside the window. They are included in the denominator for all E runs, but not the denominator for known E entries. Origin D is microstate D, not B7's contrast D=ΔE−ΔC.

Expected outgoing probabilities in the detailed tables are ratios of expected counts. They are not claimed to be expectations of random ratios, and are not the primary test statistic.

Statistics: 50,000 two-sided paired subject-vector sign flips; maximum absolute studentized t across each family for FWER correction. Validity assumes independent subjects and joint symmetry of subject differences under the null. Use `(b+1)/(B+1)` Monte Carlo p-values. Report mean changes, Cohen's dz, and pointwise 95% participant-bootstrap percentile intervals from 20,000 draws. Intervals are not multiplicity-adjusted.

Planned sensitivity checks:

1. Combine all 18 hypotheses on the common N=134 sample into one max-|t| family.
2. Match trial counts within each subject to the smaller condition. Repeat without-replacement subsampling of the larger condition 200 times, average primary contrasts, and test the four contrasts on N=137. This is a sampling sensitivity check, not an independent replication.

## Validation and limits

- Exact reproduction of historical counts/denominators in 20,550 transition-table cells; maximum probability difference 1.11e-16.
- Agreement with 2,740 historical run counts; independent sample-vs-run transition checks on 87,976 trial-windows.
- Exhaustive enumeration of all valid words of lengths 1–7 agrees with the dynamic program. Seven tests cover the null, trial boundaries, missing-label gaps, origins, undefined values, sampling constraints and t statistics.
- These checks start from stored labels. They do not independently reproduce EEG preprocessing/back-fitting.
- No primary or secondary effect passes its planned FWER threshold. Non-significance does not establish equivalence or refute the earlier C-coverage decrease/E-coverage increase.
- Conclusions are conditional on this null, windows and smoothing. Short windows contain few runs. Time-locked nonstationarity is not retained by the null. No causal, functional-network or clinical claim follows.
- P2.4 remains the separate integrated team validation. The package provides all labels, per-trial matrices, subject features, settings and a run-order sampler for integration or alternative nulls.

## Sources

- [Task scope](https://github.com/jimmytrn154/AI-based-Neural-Data-Science/blob/main/docs/TEAM_TASKS.md)
- [Team progress](https://github.com/jimmytrn154/AI-based-Neural-Data-Science/blob/main/PROGRESS.md)
- [Original metric definitions](https://drive.google.com/file/d/1rXlJDpaRbME6qyu5j8UlvlcfI1q914Lm/view)
- [pycrostates epoch-transition boundary warning](https://pycrostates.readthedocs.io/en/stable/api/generated/pycrostates.segmentation.EpochsSegmentation.html)
