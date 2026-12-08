"""Model comparison, matched inputs (Dec 9): EEGNet v2 on 62 channels, Simon or Rest, both targets.

Protocol: config.yaml -> phase4.eegnet_v2 for every run (scripts/p4b_eegnet_v2.run_fold: validation
at step 0 and every 50 steps, best checkpoint, subject-balanced sampling of <= 32 trials/windows
per subject per epoch, dropout 0.5, z-score from fitting subjects). Folds: repeat 1 of
phase3_folds.csv (MoCA) and of phase3_folds_pd.csv (PD vs control), 5 folds each.

Inputs (62 channels = the LaBraM-mapped list, no I1 / I2):
  simon  Simon cue epochs, correct trials (simon_conditions.keep_trials), -0.2 to 0.8 s, 128 Hz:
         the v1 cache (results/eegnet_cache/, 64 ch) with I1 and I2 dropped by name
  rest   the LaBraM probe's 4-s Rest windows resampled to 128 Hz (scripts/mc_inputs.py,
         results/eegnet_cache_rest/), [windows, 62, 512]; subject prediction = mean of window
         probabilities

Writes (no labels)
  results/exploratory/mc_eegnet_<input>_oof.csv     subject_id, target, prob, fold
  results/exploratory/mc_eegnet_<input>_log.csv     per fold: best step, losses, sizes, seconds
  results/exploratory/mc_eegnet_<input>_curves.csv  validation curves
Run from the repo root:  python scripts/mc_eegnet.py --input simon|rest
"""
import argparse
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import numpy as np
import pandas as pd

import p4b_eegnet as v1
import p4b_eegnet_v2 as v2
from src import io as pio

cfg = pio.load_config()
FEAT, OUT = REPO / "results" / "features", REPO / "results" / "exploratory"
CH62 = [str(c) for c in np.load(OUT / "labram_embeddings.npz")["channels"]]


def load(input_):
    feat = pd.read_csv(FEAT / "phase3_features.csv").set_index("subject_id")
    ids = list(feat.index)
    subj = pio.load_subjects(cfg).set_index("subject_id").loc[ids]
    labels = {"moca": feat["target"].astype(int),
              "diagnosis": subj["group"].map({"PD": 1, "Control": 0}).astype(int)}
    folds = {}
    for t, fn in (("moca", "phase3_folds.csv"), ("diagnosis", "phase3_folds_pd.csv")):
        f = pd.read_csv(FEAT / fn)
        folds[t] = f[f.repeat == 1].set_index("subject_id")["fold"]
        assert set(folds[t].index) == set(ids)
    if input_ == "simon":
        ch64 = pio.load_epochs(ids[0], "Simon", "cue", cfg)["ch_names"]   # v1 cache channel order
        sel = [ch64.index(c) for c in CH62]
        X = {s: np.ascontiguousarray(np.load(v1.CACHE / f"{s}.npy")[:, sel]) for s in ids}
    else:
        X = {s: np.load(REPO / "results" / "eegnet_cache_rest" / f"{s}.npy") for s in ids}
    shapes = {x.shape[1:] for x in X.values()}
    assert len(shapes) == 1, shapes
    return ids, X, labels, folds, shapes.pop()


def main(input_):
    v1.DEVICE, why = v1.pick_device()
    t0 = time.perf_counter()
    ids, X, labels, folds, shape = load(input_)
    n = pd.Series({s: len(X[s]) for s in ids})
    print(f"{why}; input {input_}: {len(ids)} subjects, segment shape {shape}, per subject {n.min()}-{n.max()} "
          f"(median {n.median():.0f}); loaded in {time.perf_counter() - t0:.0f} s", flush=True)
    oofs, curves, logs = [], [], []
    for t in ("moca", "diagnosis"):
        for k in range(1, 6):
            oof, curve, info = v2.run_fold(t, k, ids, X, labels[t], folds[t], predict_test=True)
            oofs.append(oof); curves.append(curve.assign(input=input_)); logs.append({"input": input_, **info})
            print(f"{input_} {t} fold {k}: best step {info['best_step']}/{info['steps_run']} "
                  f"(step 0 chosen: {info['best_step_is_0']}), best val loss {info['best_val_loss']:.4f} "
                  f"(step 0 {info['val_loss_step0']:.4f}), {info['seconds']:.0f} s", flush=True)
    oof = pd.concat(oofs).sort_values(["target", "subject_id"])
    assert oof.groupby("target").subject_id.nunique().eq(len(ids)).all()
    for t, g in oof.groupby("target"):                       # labels used only for this check
        assert (g.set_index("subject_id")["label"] == labels[t].loc[g.subject_id]).all()
    oof.drop(columns="label").to_csv(OUT / f"mc_eegnet_{input_}_oof.csv", index=False)
    pd.DataFrame(logs).to_csv(OUT / f"mc_eegnet_{input_}_log.csv", index=False)
    pd.concat(curves).to_csv(OUT / f"mc_eegnet_{input_}_curves.csv", index=False)
    print(f"done in {(time.perf_counter() - t0) / 60:.1f} min")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", choices=["simon", "rest"], required=True)
    main(ap.parse_args().input)
