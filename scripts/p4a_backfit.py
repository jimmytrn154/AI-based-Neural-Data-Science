"""P4a.1: back-fit the K5 templates to the continuous Oddball and Interval Timing data.

config.yaml -> phase4.generalization: subject rules subjects.oddball / subjects.intervaltiming
(select_subjects), the same preprocessing and back-fit as microstates_task.csv
(pp.preprocess_raw, ms.backfit with microstates.backfit, ms.segmentation_metrics),
templates_K5.fif without refitting, and the recording QC of microstates.recording_qc
(template GEV on all GFP peaks after the 3-SD cut, robust z per task, exclude z < -3).
The Rest / Simon QC used the pass-1 templates because the templates were being fitted;
these tasks are not refitted, so their QC uses the final K5 templates.

Writes
  results/features/microstates_oddball.csv, microstates_timing.csv
      one row per subject_id; columns <task>_<metric>_<state> (oddball_cov_E, timing_cov_E, ...),
      as in microstates_task.csv; recordings excluded by the QC are left empty (NaN)
  results/tables/p4a_recording_qc_oddball.csv, p4a_recording_qc_timing.csv
      subject_id, task, gev_template, gev_z, excluded (no demographics)
  results/labels/<subject_id>_task-<Task>_labels.npy (git-ignored)

K4 side by side (config phase4.generalization.templates, no tests): ``--k 4`` back-fits
templates_K4.fif (A, B, C, Central) with the same code and QC, writing the same files with a
``_K4`` suffix (microstates_oddball_K4.csv, p4a_recording_qc_oddball_K4.csv,
<subject_id>_task-<Task>_labels_K4.npy).

Run from the repo root:
  python scripts/p4a_backfit.py --pilot    5 subjects per task, sanity checks only
  python scripts/p4a_backfit.py            full cohort (joblib)
  python scripts/p4a_backfit.py --k 4      K4 side by side (full cohort)
"""
import argparse
import logging
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from src import io as pio
from src import microstates as ms
from src import preprocess as pp

logging.getLogger("mne").setLevel(logging.ERROR)
cfg = pio.load_config()
K = 5                    # set from --k in main(); 5 = primary
SUFFIX = ""              # "_K4" for the K4 side-by-side files
TASKS = {"Oddball": "oddball", "IntervalTiming": "timing"}   # task -> column / file prefix
SFREQ = cfg["preprocessing"]["resample_hz"]


def recording(sid, task, templates):
    """Back-fit one recording; return metrics, template GEV and segment-duration median."""
    start = time.perf_counter()
    raw = pp.preprocess_raw(pio.load_continuous(sid, task, cfg), cfg)
    seg = ms.backfit(raw, templates, cfg, smoothing=True)
    path = ms.labels_path(sid, task, cfg)
    path = path.with_name(path.stem + SUFFIX + path.suffix)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.save(path, seg.labels)
    row = {"subject_id": sid, **ms.segmentation_metrics(seg, TASKS[task])}
    peaks = ms.extract_peaks(raw, cfg)                       # all peaks after the 3-SD cut
    qc = {"subject_id": sid, "task": task, "gev_template": ms.template_gev(templates, peaks),
          "n_peaks": peaks.get_data().shape[1],
          "median_segment_ms": float(np.median(ms.segment_durations_ms(seg.labels, SFREQ))),
          "seconds": time.perf_counter() - start}
    return row, qc


def _run(sid, task, templates, k, suffix):
    """Worker entry point: set the module globals in the joblib worker, then back-fit."""
    global K, SUFFIX
    K, SUFFIX = k, suffix
    return recording(sid, task, templates)


def pilot_ids(table, n=5):
    """Fixed mixed sample: 3 PD and 2 controls (seeded)."""
    rng = np.random.default_rng(cfg["random_seed"])
    pd_ids = sorted(table.loc[table.group == "PD", "subject_id"])
    hc_ids = sorted(table.loc[table.group == "Control", "subject_id"])
    return sorted(rng.choice(pd_ids, 3, replace=False).tolist() + rng.choice(hc_ids, n - 3, replace=False).tolist())


def main(pilot, k):
    global K, SUFFIX
    K, SUFFIX = k, "" if k == 5 else f"_K{k}"
    templates = ms.load_templates(K, cfg)
    states = list(templates.cluster_names)
    assert states == cfg["microstates"]["confirmed_labels"][K], states
    print("Back-fit options:", ms.backfit_options(cfg), "| states:", states)
    jobs = []
    for task in TASKS:
        table, counts = pp.select_subjects(task, cfg)
        print(f"\n{task} subject flow:\n{counts.to_string(index=False)}")
        ids = pilot_ids(table) if pilot else sorted(table.subject_id)
        jobs += [(sid, task) for sid in ids]

    t0 = time.perf_counter()
    res = Parallel(n_jobs=1 if pilot else 12, verbose=0 if pilot else 5)(
        delayed(_run)(sid, task, templates, K, SUFFIX) for sid, task in jobs)
    wall = time.perf_counter() - t0
    qc = pd.DataFrame([r[1] for r in res])
    print(f"\nWall-clock {wall / 60:.1f} min for {len(jobs)} recordings "
          f"(per recording median {qc.seconds.median():.1f} s, max {qc.seconds.max():.1f} s)")

    ok = True
    for task, prefix in TASKS.items():
        rows = pd.DataFrame([r[0] for r, (_, t) in zip(res, jobs) if t == task]).set_index("subject_id")
        q = qc[qc.task == task].set_index("subject_id")
        cov = rows[[f"{prefix}_cov_{s}" for s in states]]
        checks = {
            "coverage sums to 100% (each recording)": np.allclose(cov.sum(axis=1), 100, atol=0.01),
            "median segment duration 60-120 ms (each recording)": q.median_segment_ms.between(60, 120).all(),
            "no state ~0% (median coverage of each state > 1%)": (cov.median() > 1).all(),
        }
        print(f"\n{task}: median segment ms {q.median_segment_ms.round(0).tolist()}")
        print(f"  median coverage per state {cov.median().round(1).to_dict()}")
        print(f"  min coverage per state {cov.min().round(2).to_dict()}")
        print(f"  template GEV {q.gev_template.round(3).tolist() if pilot else q.gev_template.describe().round(3).to_dict()}")
        for name, passed in checks.items():
            print(f"  {'PASS' if passed else 'FAIL'}  {name}")
            ok &= bool(passed)
        if pilot:
            continue
        q = ms.flag_recordings(q.reset_index()[["subject_id", "task", "gev_template"]].assign(
            task=task), cfg)
        flagged = set(q.loc[q.excluded, "subject_id"])
        print(f"  recording QC (z < {cfg['microstates']['recording_qc']['exclude_if_z_below']}): "
              f"{len(flagged)} excluded {sorted(flagged)}")
        rows.loc[sorted(flagged), :] = np.nan
        rows.sort_index().to_csv(pio.results_dir(cfg, "features", f"microstates_{prefix}{SUFFIX}.csv"))
        q.to_csv(pio.results_dir(cfg, "tables", f"p4a_recording_qc_{prefix}{SUFFIX}.csv"), index=False)
    if pilot:
        print("\nPILOT", "PASSED" if ok else "FAILED")
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--k", type=int, default=5, choices=[4, 5])
    a = ap.parse_args()
    main(a.pilot, a.k)
