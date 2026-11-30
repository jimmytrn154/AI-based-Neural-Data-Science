# P2.3 results | Seonwoo Kim | 18 November 2026

- **Main finding: no C↔E condition contrast passes the planned family-wise correction under the specified occurrence-preserving null.**
- Input: 137 participants, 43,988 retained correct trials; unchanged saved K=5 labels.
- Completed observed-versus-expected transitions, directional asymmetry, origins of E entries, and equal-trial-count sensitivity.

## Primary results

The metric is `(observed count−expected count)/all non-self transitions`. Changes are incongruent minus congruent, expressed in percentage points. This is not the outgoing conditional probability. N=137; 50,000 subject sign flips; one maximum-|t| family of four tests.

| Window | Direction | Change (pp) | Pointwise 95% CI (pp) | FWER p |
| --- | --- | --- | --- | --- |
| N2 | C → E | +0.336 | [+0.060, +0.627] | 0.0770 |
| N2 | E → C | -0.342 | [-0.629, -0.077] | 0.0600 |
| THETA | C → E | -0.061 | [-0.226, +0.103] | 0.9009 |
| THETA | E → C | +0.245 | [+0.046, +0.456] | 0.0719 |

All corrected p-values are above .05. This does not establish equivalence or absence of an effect. The 95% intervals are pointwise, not simultaneous; use the corrected p-values for family-wise conclusions.

## Secondary and sensitivity results

No test survives the secondary 14-test correction: outgoing C→E/E→C probabilities, net directional share, and A–D shares of known E entries in both windows. Use a common N=134 sample because sub-C029, sub-P064 and sub-P068 have undefined N2 E-entry/outgoing ratios. All 137 remain in the primary analysis.

The conclusion is unchanged after equalizing trial counts, and after combining all 18 tests on the common N=134 sample.

| Window | Direction | Main p (N=137) | Equal trials p (N=137) | 18-test p (N=134) |
| --- | --- | --- | --- | --- |
| N2 | C → E | 0.0770 | 0.0796 | 0.3831 |
| N2 | E → C | 0.0600 | 0.0580 | 0.2862 |
| THETA | C → E | 0.9009 | 0.8909 | 0.9993 |
| THETA | E → C | 0.0719 | 0.0760 | 0.2539 |

## Interpretation

The earlier C-coverage decrease and E-coverage increase do not by themselves imply a direct C→E transition increase. This analysis does not establish such an increase and does not invalidate the coverage findings. Do not equate B7's D=ΔE−ΔC contrast with microstate D or with a direct transition.

## Validation and handoff

- All 137 source NPZ hashes and retained arrays were verified.
- Reproduced 20,550 historical transition cells with zero count/denominator mismatches; maximum probability error 1.11e-16.
- Matched 2,740 run counts and checked sample-versus-run counting for 87,976 trial-windows. Seven independent tests passed.
- This verifies calculations from stored labels, not independent EEG preprocessing/back-fitting.
- P2.3 outputs are complete under the documented method. The separate integrated P2.4 validation remains a team task.
- The null preserves run counts within each trial's valid blocks and randomizes endpoints. Conclusions are conditional on this choice. Alternative nulls should be labeled as sensitivity analyses.
- Tables: `tables/`; plots: `figures/`; code: `../02_code/`; exact used inputs: `../01_data/`.
