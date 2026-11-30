# Historical EEG extraction context

These exact files were recovered from `simon_conflict_team_handoff_part1.zip` (SHA-256 `610f1a35d12d944bc691997705be0cc3e069e66b5419811b7064df79738e96c2`). They document how the included trial labels were made. They were not executed to refit EEG during this revision.

- `notebooks/seonwoo_state_probabilities.py`: trial rule and full-epoch filter/resample/back-fit before cropping.
- `src/microstates.py`, `config.yaml`: shared K=5 back-fit and smoothing settings.
- `results/templates/templates_K5.fif`: original shared template.
- `reference/seonwoo_state_probabilities.npz`: archived 137-person S4 probability reference; the new CSV verification checks against it.
- `run_reextract.py`, `reference/cohort_manifest.json`, `reference/required_inputs.csv`, `requirements_restart.txt`: historical extraction entry point and dependencies. Raw EEG is additionally required to execute that entry point. It uses its archived config, not a replacement for the current GitHub config.

For this revision use `../../export_trial_sequences.py`; no historical extraction or raw EEG is needed. The independent source-metadata read script is `../read_epoch_metadata.py`. Its temporary authenticated URL job files are intentionally absent; original Drive URLs and extract hashes are recorded in `01_data/epoch_metadata/source_manifest.json` from the package root.
