# P2.3 single trial sequences for Bohyeon and Chuong

- **Purpose:** supply the ordered cue-locked A–E sequences required by P2.4 segment-shuffle / Markov surrogate analyses, and preserve the existing P2.3 results for integration.
- **Main file:** `03_results/features/p2_3_trial_label_sequences.csv`. Intended repository path: `results/features/p2_3_trial_label_sequences.csv`.
- **Coverage:** 137 participants, 43,988 retained correct trials, 251 samples per trial, 11,040,988 sample rows plus one header. Each trial spans −200 to 800 ms inclusive at 250 Hz.
- **Start here:** read `03_results/validation/trial_sequence_validation.json`, then use `02_code/trial_sequence_loader.py` or the example below. The CSV is large; read it in chunks rather than as a spreadsheet.

## Column definitions

| Column | Exact definition |
|---|---|
| `subject_id` | Original anonymized participant ID; no change to the 137-person cohort |
| `trial` | **Zero-based original TSV row position**, identical to the cue-locked epoch row from `match_trials`; not the TSV column named `trial`. Removed trials leave gaps. Use `tsv.iloc[trial]`, not `tsv[tsv.trial == trial]`. |
| `sample` | **Zero-based index in the full resampled epoch**, retained as 200…450. It is not renumbered after cropping. A cropped-array index is `sample - 200`. |
| `time_ms` | Cue-relative time: `-1000 + 4 * sample`, hence −200, −196, …, 800 ms. The cue sample is 250. |
| `label` | Literal text `A`, `B`, `C`, `D`, `E`, or `-1`. Original numeric NPZ codes 0…4 map to A…E; −1 remains unlabelled. |
| `condition` | Lowercase `congruent` or `incongruent`; original `beh_congruentcondition` codes are 1 and 2 respectively. |
| `accuracy` | Original `beh_accuracy`; all exported values equal 1 because this export follows the correct-only Simon rule. |
| `rt_ms` | Original behavioural reaction time `beh_rt` in milliseconds; not the `rt_eeg` seconds field. |

- Unique key: `(subject_id, trial, sample)`. Sort order: participant ID, original trial row, original sample index. Do not renumber trials or concatenate participant/trial sequences.
- `p2_3_trial_index.csv` has one row per retained trial, maps to the TSV's `source_trial_value`, the NPZ trial-array index, and the first data row in the long CSV (zero-based, excluding its header). It also records condition, accuracy, RT and validated `bad_epoch=False`.
- No group, age or sex columns are included in either export. Do not interpret an ID prefix as a replacement for the project's clinical metadata.

## What was validated

1. All 137 original TSV hashes match the hashes recorded when the labels were extracted. Conditions, accuracy, reaction times and retained row identities are checked against those TSVs.
2. `badEpoch`, the original time grid, sampling rate and data shape are read from each of the 137 cue-locked HDF5 files. The exact retained row set equals `beh_accuracy == 1 AND NOT badEpoch AND 150 <= beh_rt <= 1500`; each condition has at least 40 retained trials.
3. Every exported CSV label, timestamp and trial field is read back and compared to the original NPZ / source table. All 11,040,988 labels are checked, including −1.
4. Transition counts and outgoing denominators are recalculated from the CSV for analysis, N2 and theta windows and compared across all 20,550 historical matrix cells. The N2/theta per-trial matrices are also compared across 87,976 trial-window pairs.
5. Exact expected counts are recomputed from the CSV sequences and compared with all archived N2/theta trial matrices. Participant-level P2.3 features and condition differences are checked using these recomputed observed and expected counts. The original S4 state probabilities are also reproduced from the CSV labels. No new p-values are substituted for the original results.

The new check reads source HDF5 metadata, not all EEG signal bytes; it does not recheck the full raw EEG hash or rerun EEG preprocessing/back-fitting. The original extraction's recorded raw-file hashes and validation records remain included. See `01_data/epoch_metadata/source_manifest.json` for the source metadata reads and `trial_source_checks.csv` for the trial-rule checks.

## Processing and boundaries

- The preserved extraction code filters each full original epoch (−1000 to 2498 ms sampled at 500 Hz) at 2–20 Hz, resamples to 250 Hz, and back-fits the shared K=5 templates **before** cropping. The resulting full label epoch is −1000 to 2496 ms, 875 samples.
- Archived back-fit settings: factor 10, half-window size 10 samples, minimum segment length 5 samples, `reject_edges=True`; state order A–E. This export changes none of them.
- `reject_edges=True` refers to the first/last segment of the **full epoch**. Do not relabel the first/last segment of the cropped −200…800 ms window as −1. Do not fill −1 or remove it before transition counting.
- A transition requires two neighbouring, valid, different labels within the same trial and selected window. Self-transitions and transitions across −1, trial boundaries or window boundaries are excluded.
- N2 selects 200≤time_ms≤350 (38 samples: 200…348); theta selects 400≤time_ms≤750 (88 samples: 400…748). Inclusive endpoints are intentional.
- Cropping can truncate runs. The full 875-sample NPZs are included if a subsequent method needs the surrounding run context. Surrogate definitions must specify what happens to run durations, endpoints and gaps.

## Minimal loading example

From the package root:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path("02_code").resolve()))
from trial_sequence_loader import iter_trials

for info, time_ms, labels in iter_trials():
    use = (time_ms >= 200) & (time_ms <= 350)
    sequence = labels[use]  # A=0 ... E=4, unlabelled=-1
    # Analyse this trial separately. Keep -1 as a gap.
```

Check one participant with `python 02_code/trial_sequence_loader.py --subject sub-C001`.

## Reproduce the export and checks

```sh
python -m pip install -r 02_code/requirements.txt
python 02_code/export_trial_sequences.py --output-dir reproduced_export
```

Expected final message: `P2_3_TRIAL_SEQUENCE_EXPORT_AND_VALIDATION_PASS`. This needs only the files in this ZIP. Use the root README for the separate full statistical rerun. `02_code/source_reference/extraction_context/` preserves the original EEG extraction code, configuration, K=5 template and reference probabilities for auditing; running that extraction additionally requires the original EEG files.

## Scope for the team

- **Bohyeon:** use the sequences for P2.4 transition surrogates; use `p2_3_ce_transitions.csv`, detailed counts and trial matrices as benchmarks. Keep a fixed sample and prespecify the surrogate definition and multiplicity family.
- **Chuong:** map the two main CSVs to `results/features/`, retain this README and the runnable export dependencies, and review the validation JSON and checksum inventory. The long CSV is large; agree the repository storage route before publishing it. This handoff has not modified GitHub or source sharing permissions.
- **Group models:** this export remains N=137, including sub-P069. Age/sex/group joins use the team's local `subjects.csv`. Follow the Phase 2 sex-complete rule (N=136 for Simon conflict group analyses, excluding sub-P069) for the appropriate group analyses; do not confuse this with the N=134 secondary P2.3 denominator-complete sample.
- **P2.5:** this is a correct-trial sequence export. The included original TSVs contain other behavioural rows, but error-trial EEG labels are not supplied. Correct-versus-error P2.5 therefore needs a separate extraction with its own declared trial rule.
- The P2.3 inputs for transition surrogates and integration are included. The unrelated P2-B7/P2-B8 group scripts, `conflict.csv` and clinical covariates remain the team's existing inputs; their entire analysis is not recreated by this package.

## Sources

- [TEAM_TASKS at commit 74060f9](https://github.com/jimmytrn154/AI-based-Neural-Data-Science/blob/74060f948c602ea68cdab2ed488f7fc97823b43f/docs/TEAM_TASKS.md)
- [Team update](https://drive.google.com/file/d/1tCTys8NWiuDQ7gUdGXEADUXgO_2ZATgn/view)
- [Original trial tables](https://drive.google.com/drive/folders/16wepH25YgcoROlRwkzjmvXaOUYoBi2iY)
- [Original epoch files](https://drive.google.com/drive/folders/1sxemGLXjfIrltZJ6zm5wmKrwubuWSa2s)
- Frozen source files: `04_docs/source_snapshots/update_2026-11-18/`; existing extraction provenance: `01_data/provenance/`.
