# P2.3 — direct C↔E transitions

- **Completed:** observed vs occurrence-preserving expected transitions, direction asymmetry, origins of E entries, paired condition tests and equal-trial-count sensitivity.
- **Data:** unchanged K=5 saved labels from 137 participants and 43,988 correct Simon trials. N2 200–350 ms and theta 400–750 ms. No new EEG preprocessing or templates.
- **Primary measure:** `(observed C→E or E→C count − exact expected count) / all non-self transitions`, followed by incongruent minus congruent.
- **Null:** within every trial-window and valid block, preserve the run-state multiset and forbid equal adjacent run states; average uniformly over valid orders. Expected counts are exact, not Monte Carlo estimates. Endpoints may change.
- **Tests:** 50,000 paired subject-vector sign flips, max-|t| FWER over four primary tests. Primary N=137. The separate 14-test secondary family uses one common N=134 sample because three participants have undefined N2 E-entry/outgoing ratios.
- **Primary corrected p-values:** N2 C→E 0.07698; N2 E→C 0.06004; theta C→E 0.90086; theta E→C 0.07194. None passes .05.
- **Robustness:** no primary significance after matching trial counts (200 subsets per participant), or after combining all 18 tests on N=134. Secondary direction/origin/probability results also do not survive their correction.
- **Interpretation:** the observed C-down/E-up coverage pattern does not establish a direct C→E transition increase. Non-significance is not evidence of equivalence or a reversal of the earlier coverage finding.
- **Reproduction check:** all 20,550 historical transition cells match in counts and denominators; maximum probability difference 1.11e-16. All preserved input arrays match the source NPZs.

## Single-trial delivery added on 18 November 2026

- The missing sequence input is now provided: `03_results/features/p2_3_trial_label_sequences.csv`, with all 137 participants and 43,988 retained correct trials over −200…800 ms (11,040,988 rows).
- `p2_3_trial_index.csv` links original TSV rows, NPZ indices and CSV row offsets. `trial_source_checks.csv` audits each source trial mask, including actual HDF5 badEpoch flags.
- `export_trial_sequences.py` creates and verifies the export. `trial_sequence_loader.py` supplies bounded-memory trial loading. All required label/TSV/metadata inputs are in `01_data`.
- `TRIAL_SEQUENCES_README_EN.md` defines zero-based trial rows and full-epoch sample indices, the -1/boundary rules, sample sizes and exact commands.
- All four Word figure explanations are expanded to matched Korean/English sections. Figure PNG/HTML and existing statistics remain unchanged.

## Files for integration

| Deliverable | Path in this ZIP | Intended repo location |
|---|---|---|
| **Single-trial sequences** | `03_results/features/p2_3_trial_label_sequences.csv` | `results/features/p2_3_trial_label_sequences.csv` |
| Trial index | `03_results/features/p2_3_trial_index.csv` | Companion local index |
| Participant-level P2.3 features | `03_results/tables/p2_3_ce_transitions.csv` | `results/features/p2_3_ce_transitions.csv` |
| Main figure | `03_results/figures/Figure_01_CE_transitions/Figure_01_CE_transitions.png` | `results/figures/seonwoo_p2_3_ce_transitions.png` |
| Primary results | `03_results/tables/p2_3_primary_tests.csv` | Supporting results |
| Detailed observed/expected counts | `03_results/tables/p2_3_transition_details.csv` | Supporting results |
| E-origin and sensitivity figures | `03_results/figures/` | Supporting figures |
| Runnable analysis | `02_code/run_p2_3.py`, `transition_core.py`, `analysis_plan.json` | Keep these files together |
| Additional P2.4 inputs | `01_data/labels/`, `03_results/intermediate/trial_transition_counts.npz` | Full epoch context and benchmark matrices |

## Integration points

- Compare the earlier `1115 bohyeon/transition_prob` results only after aligning windows, source denominators, subjects and multiplicity families. This package does not silently replace that analysis.
- The exact null is a documented implementation choice for team review. Alternative segment-shuffle or Markov nulls should be reported as separate sensitivity analyses.
- `sample_run_order` in `transition_core.py` is provided for P2.4. Main P2.3 expectations do not rely on that sampler.
- P2.4 group-label permutation, age/sex-adjusted models and the complete team validation are not claimed complete here.
- Source code and all used data are included. No messages were sent and no repository files were changed.

## Delivery completeness and scope

`RECIPIENT_FILES.csv` names the P2.3 inputs for each recipient. No raw EEG is needed to reproduce the exported sequences or P2.3 transition calculations from this ZIP. EEG refitting remains a separate process requiring raw recordings. The long CSV should be stored through the team's agreed large-file route when integrating into GitHub.

The long CSV has no group, age or sex columns. Keep N=137 in the export; join clinical covariates locally and follow the separate N=136 sex-complete rule for relevant group analyses. The N=134 secondary transition family is a different complete-case definition. These sequences include correct trials only and cannot supply the error-trial labels needed for P2.5.
