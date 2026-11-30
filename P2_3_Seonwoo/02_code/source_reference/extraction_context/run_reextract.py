"""Re-extract trial-level K=5 Simon labels using the archived S4 pipeline.

Default input: input/epoched_data/simon and input/trial_info/simon.
The archived 137-person cohort, template, settings, and reference probabilities
are supplied with this package. --check-only requires only Python's stdlib.
"""

import argparse
import csv
import hashlib
import importlib.metadata
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def input_paths(data_root, sid):
    return [data_root / "epoched_data/simon" / f"{sid}_task-Simon_lock-cue_epo.mat",
            data_root / "trial_info/simon" / f"{sid}_task-Simon_trials.tsv"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--subjects", nargs="+", help="Start with sub-P001.")
    selection.add_argument("--all", action="store_true", help="Use the archived 137-person cohort.")
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--data-root", type=Path, default=ROOT / "input")
    parser.add_argument("--output", type=Path, default=ROOT / "results/reextracted_K5")
    parser.add_argument("--batch-size", type=int, default=16)
    args = parser.parse_args()
    if args.batch_size < 1:
        parser.error("--batch-size must be positive")
    data_root, output = args.data_root.resolve(), args.output.resolve()
    manifest = json.loads((ROOT / "reference/cohort_manifest.json").read_text(encoding="utf-8"))
    cohort = {row["subject_id"]: row for row in manifest["subjects"]}
    ids = list(cohort) if args.all else args.subjects
    if len(ids) != len(set(ids)) or set(ids) - set(cohort):
        parser.error("Choose unique subject IDs from the archived 137-person cohort.")
    print("PROJECT:", ROOT, flush=True)
    print("DATA_ROOT:", data_root, flush=True)
    print("REQUESTED_SUBJECTS:", len(ids), flush=True)
    with (ROOT / "reference/required_inputs.csv").open(encoding="utf-8-sig", newline="") as file:
        expected_sizes = {row["filename"]: int(row["bytes"]) for row in csv.DictReader(file)}
    missing, size_errors = [], []
    for sid in ids:
        for path in input_paths(data_root, sid):
            if not path.is_file():
                missing.append(str(path))
            elif path.stat().st_size != expected_sizes[path.name]:
                size_errors.append(str(path))
    print("MISSING_FILES:", len(missing))
    print("FILE_SIZE_MISMATCHES:", len(size_errors))
    for path in missing[:10]:
        print("MISSING:", path)
    for path in size_errors[:10]:
        print("SIZE_MISMATCH:", path)
    if missing or size_errors:
        print("STOP: prepare the required files listed in reference/required_inputs.csv.")
        return 1
    if args.check_only:
        print("INPUT_CHECK_PASS: expected filenames and Drive file sizes match.")
        return 0

    import numpy as np
    import yaml

    sys.path.insert(0, str(ROOT / "notebooks"))
    sys.path.insert(0, str(ROOT))
    import seonwoo_state_probabilities as original
    from src import microstates as ms

    cfg = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf-8"))
    cfg["paths"]["data_root"] = str(data_root)
    cfg["paths"]["results"] = str(ROOT / "results")
    reference_path = ROOT / "reference/seonwoo_state_probabilities.npz"
    with np.load(reference_path, allow_pickle=False) as file:
        reference = {key: file[key] for key in file.files}
    if len(cohort) != 137 or list(cohort) != reference["subject_id"].tolist():
        raise ValueError("The cohort manifest does not match the archived 137-person result.")
    metadata = json.loads(reference["metadata_json"].item())
    if (cfg["microstates"]["primary_k"] != 5
            or cfg["preprocessing"]["bandpass_hz"] != metadata["bandpass_hz"]
            or cfg["preprocessing"]["resample_hz"] != metadata["resample_hz"]
            or cfg["simon_conditions"]["analysis_window_ms"] != metadata["analysis_window_ms"]
            or ms.backfit_options(cfg) != metadata["backfit"]):
        raise ValueError("Settings differ from the archived K=5 reference. Restore package config.yaml.")
    templates = ms.load_templates(5, cfg)
    if templates.cluster_names != ["A", "B", "C", "D", "E"]:
        raise ValueError("Unexpected template state order.")
    versions = {name: importlib.metadata.version(name)
                for name in ["numpy", "scipy", "mne", "pycrostates", "h5py", "pandas"]}
    signature = original.pipeline_signature(cfg, 5)
    run_signature = original.hash_object({"s4": signature, "runner": digest(Path(__file__)),
                                          "reference": digest(reference_path)})
    label_dir, qc_dir = output / "labels", output / "qc"
    label_dir.mkdir(parents=True, exist_ok=True)
    qc_dir.mkdir(parents=True, exist_ok=True)
    reference_index = {sid: i for i, sid in enumerate(reference["subject_id"].tolist())}
    reports = []

    for number, sid in enumerate(ids, 1):
        index = reference_index[sid]
        expected_counts = reference["n_trials"][index].tolist()
        row = cohort[sid]
        if expected_counts != [row["n_congruent"], row["n_incongruent"]]:
            raise ValueError(f"{sid}: manifest trial counts differ from the reference.")
        files = input_paths(data_root, sid)
        input_hashes = {path.name: digest(path) for path in files}
        fingerprint = original.hash_object({"run": run_signature, "input_sha256": input_hashes})
        checkpoint = label_dir / f"{sid}.npz"
        reused = checkpoint.is_file()
        if reused:
            with np.load(checkpoint, allow_pickle=False) as old:
                payload = {key: old[key] for key in old.files}
            if str(payload["fingerprint"].item()) != fingerprint:
                raise ValueError(f"{sid}: an existing output has different inputs/settings. Use a new --output directory.")
            print(f"[{number}/{len(ids)}] {sid}: validating saved result", flush=True)
        else:
            print(f"[{number}/{len(ids)}] {sid}: extracting trials", flush=True)
            gfp_parts, corr_parts = [], []

            def observe_batch(inst, current_templates, labels):
                # Sufficient inputs for later GEV calculations; no GEV denominator is chosen here.
                maps = current_templates.cluster_centers_.astype(float)
                maps = maps - maps.mean(axis=1, keepdims=True)
                map_norm = np.linalg.norm(maps, axis=1, keepdims=True)
                if np.any(map_norm == 0):
                    raise ValueError("A template has zero spatial variance.")
                maps = maps / map_norm
                batch_gfp, batch_corr = [], []
                for eeg, lab in zip(inst.get_data(copy=False), labels):
                    centered = eeg - eeg.mean(axis=0, keepdims=True)
                    norms = np.linalg.norm(centered, axis=0)
                    corr = np.divide(maps @ centered, norms,
                                     out=np.full((5, centered.shape[1]), np.nan), where=norms > 0)
                    chosen = corr[np.maximum(lab, 0), np.arange(len(lab))]
                    chosen[lab < 0] = np.nan
                    batch_gfp.append(np.mean(centered ** 2, axis=0))
                    batch_corr.append(np.clip(chosen, -1, 1) ** 2)
                gfp_parts.append(np.stack(batch_gfp))
                corr_parts.append(np.stack(batch_corr))

            payload = original.process_subject(sid, cfg, templates, expected_counts,
                                               args.batch_size, batch_observer=observe_batch)
            payload["gfp_squared_full_v2"] = np.concatenate(gfp_parts)
            payload["assigned_spatial_correlation_squared_full"] = np.concatenate(corr_parts)
            payload["fingerprint"] = np.asarray(fingerprint)
            payload["metadata_json"] = np.asarray(json.dumps({
                "schema": "simon_conflict_restart_v1", "created_utc": datetime.now(timezone.utc).isoformat(),
                "input_sha256": input_hashes, "package_versions": versions,
                "pipeline_signature": signature, "run_signature": run_signature,
                "gfp_squared_unit": "V^2", "unlabeled_state": -1,
                "state_label_mapping": {str(i): name for i, name in enumerate(templates.cluster_names)},
                "gfp_definition": "population spatial variance across template EEG channels",
                "assigned_correlation": "squared spatial Pearson correlation with the assigned template; NaN for unlabeled/zero-variance samples",
                "gev_note": "No duration/transition window or GEV denominator is fixed by this extraction.",
            }, sort_keys=True))

        original.check_payload(payload, sid, 5, expected_counts)
        full_labels = payload["labels_full"]
        for key in ["gfp_squared_full_v2", "assigned_spatial_correlation_squared_full"]:
            if payload[key].shape != full_labels.shape:
                raise ValueError(f"{sid}: supplemental array shape mismatch: {key}")
        if not np.isfinite(payload["gfp_squared_full_v2"]).all() or np.any(payload["gfp_squared_full_v2"] < 0):
            raise ValueError(f"{sid}: invalid GFP-squared values.")
        corr = payload["assigned_spatial_correlation_squared_full"]
        active = (full_labels >= 0) & (payload["gfp_squared_full_v2"] > 0)
        if not np.isfinite(corr[active]).all() or not np.isnan(corr[full_labels < 0]).all():
            raise ValueError(f"{sid}: invalid assigned-template correlation values.")
        if not np.isin(payload["trial_condition"], [1, 2]).all():
            raise ValueError(f"{sid}: unexpected trial condition.")
        if [int(np.sum(payload["trial_condition"] == c)) for c in [1, 2]] != expected_counts:
            raise ValueError(f"{sid}: trial-condition count mismatch.")
        crop = (payload["times_ms_full"] >= metadata["analysis_window_ms"][0]) & (payload["times_ms_full"] <= metadata["analysis_window_ms"][1])
        recovered = original.probabilities_by_condition(full_labels[:, crop], payload["trial_condition"], 5)
        for key, values in zip(["probabilities", "probabilities_all_trials", "n_labeled", "n_trials"], recovered):
            if not np.allclose(payload[key], values, rtol=0, atol=1e-12, equal_nan=True):
                raise ValueError(f"{sid}: saved {key} is inconsistent with the trial labels.")

        checks = {
            "state_order_matches": payload["state_names"].tolist() == reference["state_names"].tolist(),
            "time_axis_matches": np.array_equal(payload["times_ms"], reference["times_ms"]),
            "trial_counts_match": np.array_equal(payload["n_trials"], reference["n_trials"][index]),
            "labeled_counts_match": np.array_equal(payload["n_labeled"], reference["n_labeled"][index]),
        }
        for key in ["probabilities", "probabilities_all_trials"]:
            checks[key + "_match"] = bool(np.allclose(payload[key], reference[key][index],
                                                      rtol=0, atol=1e-10, equal_nan=True))
        difference = np.abs(payload["probabilities"] - reference["probabilities"][index])
        max_difference = float(np.nanmax(difference)) if np.isfinite(difference).any() else None
        report = {"subject_id": sid, "status": "PASS" if all(checks.values()) else "REFERENCE_MISMATCH",
                  "cache_reused": reused, "n_congruent": expected_counts[0], "n_incongruent": expected_counts[1],
                  "label_shape": list(full_labels.shape), "max_abs_probability_difference": max_difference,
                  "checks": {key: bool(value) for key, value in checks.items()}, "input_sha256": input_hashes,
                  "package_versions": versions}
        (qc_dir / f"{sid}.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        if not all(checks.values()):
            failed = output / "diagnostics" / f"{sid}.npz"
            original.save_npz_atomic(failed, **payload)
            print("STOP: reference mismatch. See", qc_dir / f"{sid}.json")
            print("Diagnostic trial data:", failed)
            return 1
        if not reused:
            original.save_npz_atomic(checkpoint, **payload)
        reports.append(report)
        print(f"PASS {sid}: trials={sum(expected_counts)}, labels={full_labels.shape}, max_abs_probability_difference={max_difference}", flush=True)

    summary = {"status": "PASS", "requested_subjects": len(ids), "completed_subjects": len(reports),
               "subject_ids": ids, "output_directory": str(output),
               "max_abs_probability_difference": max(r["max_abs_probability_difference"] or 0 for r in reports),
               "package_versions": versions, "note": "Trial data extraction and archived-probability reproduction; condition metrics/statistical tests are a subsequent step."}
    summary_path = output / ("summary_all.json" if args.all else "summary_subset.json")
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("REEXTRACTION_PASS:", len(reports), "subjects", flush=True)
    print("SUMMARY:", summary_path, flush=True)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print("REEXTRACTION_ERROR:", type(error).__name__, str(error), flush=True)
        raise SystemExit(1)
