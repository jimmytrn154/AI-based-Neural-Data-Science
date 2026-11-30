# P2.3 team handoff — Seonwoo Kim

**Updated single-trial handoff, 18 November 2026.** Bohyeon and Chuong: start with `04_docs/TRIAL_SEQUENCES_README_EN.md`. The requested long-form sequences are in `03_results/features/p2_3_trial_label_sequences.csv` (137 participants, 43,988 trials, 11,040,988 sample rows). The companion trial index and original P2.3 features are also included.

For the completed statistical results and figures, open `03_results/REPORT_EN.html`; the Korean version is `REPORT_KR.html`. These reports retain the original analysis.

| Folder | Contents |
|---|---|
| `01_data` | All 137 original label NPZs, 137 original trial tables, 137 source epoch metadata extracts, prior comparison tables and provenance |
| `02_code` | CSV export and verification, chunked loading, exact expected transitions, statistics, reporting and original extraction references |
| `03_results` | New trial-sequence CSV and trial index, original statistical tables, figures, bilingual Word notes and validation |
| `04_docs` | Methods, variable guide, short handoff note and source-document snapshots |

The planned four-test primary family finds no corrected C↔E condition difference. Equal-trial-count sensitivity gives the same conclusion. This neither proves equivalence nor invalidates the earlier coverage findings.

An independent run of the original ZIP reproduced all 9 result CSVs and every array in the 2 intermediate NPZs. This revision adds source-validated single-trial sequences and rewrites all four bilingual Word explanations. Existing label NPZs, statistical tables, intermediate matrices and figure PNG/HTML files remain byte-identical. See `03_results/validation/package_validation.json` and `trial_sequence_validation.json`.

Each of the four folders under `03_results/figures` contains exactly one 600-dpi PNG, one standalone vector HTML file (open in Microsoft Edge), and one Word explanation. The images contain only plot elements and titles. Each Word note has three Korean pages and three fully corresponding English pages, explaining terms, calculation examples, actual numbers, interpretation, limitations and an English manuscript caption. Figures 1–4 cover C–E transitions, E-entry origins, directional asymmetry and trial-count sensitivity.

Use `04_docs/TEAM_HANDOFF_EN.md` for a short summary and `04_docs/METHODS_EN.md` for exact definitions. Participant-level features for integration are in `03_results/tables/p2_3_ce_transitions.csv`. P2.4 remains the separate integrated team validation.

## Export verification from this ZIP only

```sh
python -m pip install -r 02_code/requirements.txt
python 02_code/export_trial_sequences.py --output-dir reproduced_export
python 02_code/trial_sequence_loader.py --subject sub-C001
```

Expected export message: `P2_3_TRIAL_SEQUENCE_EXPORT_AND_VALIDATION_PASS`. Read the trial-sequence README before using trial/sample indices or designing surrogates. This correct-only export does not contain error-trial labels for P2.5. The recipient checklist is `04_docs/RECIPIENT_FILES.csv`.

## Reproduce the statistical analysis from this ZIP only

Extract everything and open a terminal in this folder. Python 3.12.14 was used. Installing dependencies needs internet; the analysis itself does not.

```sh
python -m pip install -r 02_code/requirements.txt
python 02_code/run_p2_3.py --output-dir reproduced_results
python 02_code/make_outputs.py --results-dir reproduced_results
```

Expected messages: `P2_3_ANALYSIS_PASS` and `P2_3_REPORTS_AND_FIGURES_PASS`.

Optional core tests: `python 02_code/test_transition_core.py`.

Check file integrity with `python 02_code/verify_package.py`. `FILE_MANIFEST.csv` records each file's SHA-256 and size.

The included label-only NPZs preserve all used arrays exactly, including 875 full-epoch labels per retained trial. They omit unused GFP/correlation arrays and raw EEG. Original trial tables and small badEpoch/time metadata extracts are additionally supplied for this export revision. Source ZIPs are therefore not needed to rerun P2.3. The original preprocessing/back-fitting cannot be rerun from this reduced package.

All condition differences are incongruent minus congruent. Ratios are stored on a 0–1 scale; `_pp` fields are already in percentage points. Undefined ratios remain NaN.

The code can be run from any directory: included input paths are resolved relative to the code location. Use an explicit new output directory to preserve the delivered outputs. `02_code/source_reference` contains historical reference code, not additional required entry points.
