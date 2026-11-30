"""Create the self-contained, lossless label-only inputs from the two source ZIPs.

The analysis uses saved state labels, not EEG, GFP or template correlations.
The full original arrays are preserved for every retained key, with SHA-256 checks.
"""
from __future__ import annotations
import argparse, hashlib, io, json, zipfile
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
KEYS = ["subject_id", "state_names", "condition_names", "condition_codes",
        "trial_row_zero_based", "trial_condition", "trial_rt_ms",
        "times_ms_full", "labels_full", "n_trials", "fingerprint", "metadata_json"]

def sha(b):
    return hashlib.sha256(b).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-archives", type=Path, required=True)
    args = ap.parse_args()
    out = ROOT / "01_data"
    labels = out / "labels"
    baseline = out / "previous_extraction"
    provenance = out / "provenance"
    for d in (labels, baseline, provenance): d.mkdir(parents=True, exist_ok=True)
    archives = sorted(args.source_archives.glob("simon_conflict_team_handoff_part*.zip"))
    if len(archives) != 2: raise ValueError("Exactly two source archives are required")
    rows, arrays, archive_rows = [], [], []
    window_patterns = {"n2": Counter(), "theta": Counter()}
    copied = ["transition_probabilities.csv", "ce_transitions.csv", "condition_metrics.csv",
              "condition_window_qc.csv", "input_manifest.csv", "summary_metrics.json", "METHODS_KR.md"]
    source_hashes = None
    for archive in archives:
        archive_rows.append({"file": archive.name, "size_bytes": archive.stat().st_size,
                             "sha256": sha(archive.read_bytes())})
        with zipfile.ZipFile(archive) as z:
            for f in copied:
                name = "simon_conflict_team_handoff/results/condition_metrics_K5/" + f
                if name in z.namelist():
                    (baseline / f).write_bytes(z.read(name))
            if source_hashes is None and (baseline / "input_manifest.csv").exists():
                manifest = pd.read_csv(baseline / "input_manifest.csv")
                print("Source manifest columns:", manifest.columns.tolist(), flush=True)
                hash_col = next(c for c in manifest.columns if "sha256" in c)
                source_hashes = dict(zip(manifest.subject_id, manifest[hash_col]))
            for f in ["config.yaml", "HANDOFF_SOURCES.md", "METHODS_EN.md",
                      "validation/simon_conflict_full_validation.json",
                      "validation/package_validation.json", "results/reextracted_K5_full/summary_all.json"]:
                name = "simon_conflict_team_handoff/" + f
                if name in z.namelist():
                    (provenance / Path(f).name).write_bytes(z.read(name))
            old_runner = "simon_conflict_team_handoff/run_condition_metrics_v11.py"
            if old_runner in z.namelist():
                d = ROOT / "02_code" / "source_reference"
                d.mkdir(exist_ok=True)
                (d / "run_condition_metrics_v11.py").write_bytes(z.read(old_runner))
            for name in sorted(z.namelist()):
                if "/labels/" not in name or not name.endswith(".npz"): continue
                raw = z.read(name)
                with np.load(io.BytesIO(raw), allow_pickle=False) as npz:
                    data = {k: npz[k] for k in KEYS}
                sid = str(data["subject_id"])
                if any(r["subject_id"] == sid for r in rows): raise ValueError("Duplicate subject")
                assert sha(raw) == source_hashes[sid], (sid, "source checksum mismatch")
                lab, times, cond = data["labels_full"], data["times_ms_full"], data["trial_condition"]
                assert lab.shape == (len(cond), 875)
                assert np.array_equal(data["state_names"], list("ABCDE"))
                assert np.array_equal(data["condition_codes"], [1, 2])
                assert np.all(np.isin(lab, [-1, 0, 1, 2, 3, 4]))
                assert np.allclose(np.diff(times), 4, atol=1e-8)
                assert np.all((data["trial_rt_ms"] >= 150) & (data["trial_rt_ms"] <= 1500))
                assert np.array_equal([np.sum(cond == c) for c in [1, 2]], data["n_trials"])
                dest = labels / (sid + ".npz")
                np.savez_compressed(dest, **data)
                with np.load(dest, allow_pickle=False) as check:
                    for k, a in data.items():
                        assert np.array_equal(a, check[k], equal_nan=True) if a.dtype.kind in "fc" else np.array_equal(a, check[k])
                        arrays.append({"subject_id": sid, "key": k, "shape": str(a.shape),
                                       "dtype": str(a.dtype), "array_sha256": sha(a.tobytes(order="C"))})
                rows.append({"subject_id": sid, "n_trials": len(cond),
                             "n_congruent": int(np.sum(cond == 1)), "n_incongruent": int(np.sum(cond == 2)),
                             "source_archive": archive.name, "source_member": name,
                             "source_npz_sha256": sha(raw), "input_path": "labels/" + dest.name,
                             "input_npz_sha256": sha(dest.read_bytes())})
                for window, (lo, hi) in {"n2": (200, 350), "theta": (400, 750)}.items():
                    y = lab[:, (times >= lo - 1e-7) & (times <= hi + 1e-7)]
                    for trial in y:
                        starts = np.r_[True, trial[1:] != trial[:-1]]
                        runs = trial[starts]
                        for block in np.split(runs, np.where(runs < 0)[0]):
                            block = block[block >= 0]
                            if len(block): window_patterns[window][tuple(np.bincount(block, minlength=5))] += 1
    df = pd.DataFrame(rows).sort_values("subject_id")
    assert len(df) == 137 and int(df.n_trials.sum()) == 43988
    assert set(df.subject_id) == set(source_hashes)
    df.to_csv(out / "input_manifest.csv", index=False)
    pd.DataFrame(arrays).to_csv(provenance / "array_hashes.csv", index=False)
    report = {"status": "PASS", "subjects": len(df), "trials": int(df.n_trials.sum()),
              "source_archives": archive_rows, "kept_arrays": KEYS,
              "all_original_npz_hashes_match": True, "all_kept_arrays_identical": True,
              "excluded_arrays": "GFP, assigned spatial correlation and cached probabilities; not used in P2.3",
              "patterns": {w: {"unique_count_vectors": len(c), "max_runs_in_block": int(max(map(sum, c))),
                               "blocks": sum(c.values()), "run_length_distribution": {int(n): sum(v for k,v in c.items() if sum(k)==n) for n in sorted(set(map(sum,c)))}}
                           for w, c in window_patterns.items()}}
    (provenance / "input_preparation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2), flush=True)

if __name__ == "__main__": main()
