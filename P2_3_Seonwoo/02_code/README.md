# Code map

| File | Role | Needed for a normal rerun? |
|---|---|---|
| `analysis_plan.json` | Frozen windows, null, metrics, samples, families, seeds and sensitivity settings | Yes |
| `transition_core.py` | Boundary-safe counts, exact dynamic-programming expectation, statistics and optional null sampler | Yes |
| `run_p2_3.py` | Validate inputs, calculate trial/subject metrics, run tests and write tables | Yes |
| `make_outputs.py` | Read saved tables and generate four PNG/HTML/Word figure folders plus bilingual reports | Yes, for reports |
| `publication_figures.py` | Publication layout, 600-dpi PNG and standalone vector HTML export | Yes, for figures |
| `figure_notes.py` | Complete paired Korean/English explanations, accessible definitions, examples and numerical tables in Word | Yes, for figure notes |
| `test_transition_core.py` | Seven independent algorithm/definition checks | Recommended |
| `prepare_inputs.py` | Recreate the supplied label-only inputs from the original two ZIPs | No; inputs are already included |
| `verify_package.py` | Check the SHA-256 inventory after extraction | Optional |
| `requirements.txt` | Exact installed library versions used for this run | Yes, for environment setup |
| `source_reference/` | Historical extraction code and current repo microstate code, used to inspect definitions | No; not executed by P2.3 |

Run commands are in the root README. `run_p2_3.py` uses paths relative to this package and needs no personal Windows paths or external repository checkout. Separate output folders preserve the delivered run. JSON run metadata records the code, plan and input hashes.

## Single-trial export revision

| File | Purpose |
|---|---|
| `export_trial_sequences.py` | Validate all source trial masks, export the long CSV, read it back, reproduce observed/expected transitions and compare original S4 probabilities and P2.3 features |
| `trial_sequence_loader.py` | Load complete trials with bounded memory; preserve -1 and trial boundaries |
| `figure_note_content.json` | One-to-one Korean/English explanation text, including definitions and clearly identified hypothetical examples |
| `word_style.py` | Preserved document typography and table helpers |
| `source_reference/read_epoch_metadata.py` | Actual HDF5 range-reading audit code; source URLs and metadata hashes are recorded separately without expiring access tokens |
| `source_reference/extraction_context/` | Historical extraction code, settings, templates and reference probabilities; separate archived environment |

Normal export: `python 02_code/export_trial_sequences.py --output-dir reproduced_export`.
Regenerate only Word notes: `python 02_code/figure_notes.py`.
The statistical runner, its plan, all 9 existing result tables, both intermediate NPZs and all PNG/HTML figure files are preserved.

Extraction provenance audit: `python 02_code/audit_source_pipeline.py` verifies every label file's recorded run signature against the exact archived extraction runner and S4 reference file, and checks the archived processing settings.
