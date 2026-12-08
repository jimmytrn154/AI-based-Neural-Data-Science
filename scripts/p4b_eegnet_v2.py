"""P4b v2: EEGNet-8,2 with the Dec 9 protocol (config.yaml -> phase4.eegnet_v2, pre-specified
in commit e6da477 before any v2 training).

Changes from scripts/p4b_eegnet.py (v1, unchanged and still the source of the committed v1 files):
  validation  loss at step 0 (untrained model) and every 50 optimisation steps; best checkpoint
              over all evaluations, step 0 allowed (reported if chosen); patience 10 evaluations
  sampling    each epoch, each fitting subject contributes min(32, its trials), drawn at random
              without replacement; class weights n / (2 n_class) over that balanced sample
  dropout     0.5 (Lawhern et al. 2018 cross-subject default)
  folds       MoCA: repeat 1 of phase3_folds.csv; diagnosis: repeat 1 of phase3_folds_pd.csv
Everything else (data, cache, z-scoring from fitting subjects, architecture, max-norm, Adam 1e-3,
batch 64, validation split, subject prediction = mean trial probability, seed, device) is v1's,
imported from scripts/p4b_eegnet.py.

Run from the repo root:
  python scripts/p4b_eegnet_v2.py --sanity     fold 1, both targets, validation only (no test
                                               predictions): results/tables/p4b_v2_sanity_*.csv
  python scripts/p4b_eegnet_v2.py              full 5-fold run, both targets (not run yet):
                                               results/features/p4b_eegnet_v2_oof.csv etc.
"""
import argparse
import copy
import math
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedShuffleSplit

import p4b_eegnet as v1                                    # data loading, EEGNet, loss helpers
from src import io as pio

cfg = pio.load_config()
E1, E2 = cfg["phase4"]["eegnet"], cfg["phase4"]["eegnet_v2"]
SEED = cfg["random_seed"]
T = E1["training"]
DROPOUT = E2["model"]["dropout"]                           # 0.5
PER_SUBJECT = 32                                           # eegnet_v2.sampling
EVAL_EVERY = 50                                            # eegnet_v2.validation.schedule
PATIENCE = 10                                              # evaluations
MAX_EPOCHS = E2["validation"]["max_epochs"]
LN2 = math.log(2)
FEAT, TABLES = REPO / "results" / "features", REPO / "results" / "tables"


def balanced_epoch(fit, X, rng):
    """Indices into the stacked fitting trials: min(32, n) random trials per subject, shuffled."""
    out, start = [], 0
    for s in fit:
        n = len(X[s])
        out.append(start + rng.choice(n, size=min(PER_SUBJECT, n), replace=False))
        start += n
    idx = np.concatenate(out)
    rng.shuffle(idx)
    return idx


def val_subject_auc(model, xv_t, yv, sv):
    """Subject-level AUC on the validation subjects (mean trial probability). Validation only."""
    p = pd.Series(v1.predict(model, xv_t)).groupby(sv).mean().to_numpy()
    ys = pd.Series(yv).groupby(sv).first().to_numpy()
    return roc_auc_score(ys, p) if 0 < ys.sum() < len(ys) else np.nan


def run_fold(target, fold, ids, X, y, folds, predict_test):
    test = [s for s in ids if folds[s] == fold]
    train = [s for s in ids if folds[s] != fold]
    ytr = np.array([y[s] for s in train])
    sss = StratifiedShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
    fit_i, val_i = next(sss.split(np.zeros(len(train)), ytr))
    fit, val = [train[i] for i in fit_i], [train[i] for i in val_i]
    assert not (set(fit) & set(val)) and not ((set(fit) | set(val)) & set(test))
    assert len(fit) + len(val) + len(test) == len(ids)

    xf, yf, _ = v1.stack(fit, X, y)
    xv, yv, sv = v1.stack(val, X, y)
    mu = xf.mean(axis=(0, 2), keepdims=True)              # fitting subjects only (as v1)
    sd = xf.std(axis=(0, 2), keepdims=True)
    z = lambda a: torch.from_numpy(((a - mu) / sd).astype(np.float32))
    xf_t, xv_t = z(xf), z(xv)
    del xf
    yf_t, yv_t = torch.from_numpy(yf).long(), torch.from_numpy(yv).long()

    per_subj = np.array([min(PER_SUBJECT, len(X[s])) for s in fit])
    cls = np.array([y[s] for s in fit])
    n_c = np.array([per_subj[cls == 0].sum(), per_subj[cls == 1].sum()])
    weight = torch.tensor(per_subj.sum() / (2 * n_c), dtype=torch.float32, device=v1.DEVICE)
    crit = nn.CrossEntropyLoss(weight=weight)

    torch.manual_seed(SEED)
    rng = np.random.default_rng(SEED)
    # channels and samples from the data (64 x 128 for the v1 Simon input; 62-channel Simon and
    # 62 x 512 Rest windows in scripts/mc_eegnet.py); temporal kernel stays 64 = half of 128 Hz
    model = v1.EEGNet(n_ch=xf_t.shape[1], n_t=xf_t.shape[2], p=DROPOUT).to(v1.DEVICE)
    opt = torch.optim.Adam(model.parameters(), lr=T["learning_rate"])
    bs = T["batch_size"]

    curve, step, epoch, run_loss, run_n = [], 0, 0, 0.0, 0
    def evaluate_now():
        vl = v1.mean_loss(model, crit, xv_t, yv_t)
        va = val_subject_auc(model, xv_t, yv, sv)
        curve.append({"target": target, "fold": fold, "step": step, "epoch": epoch,
                      "train_loss": run_loss / run_n if run_n else np.nan,
                      "val_loss": vl, "val_auc_subject": va})
        model.train()
        return vl

    best = evaluate_now()                                  # step 0, untrained
    best_state, best_step, wait, stop = copy.deepcopy(model.state_dict()), 0, 0, False
    start = time.perf_counter()
    model.train()
    while epoch < MAX_EPOCHS and not stop:
        epoch += 1
        idx = torch.from_numpy(balanced_epoch(fit, X, rng))
        for i in range(0, len(idx), bs):
            b = idx[i:i + bs]
            xb, yb = xf_t[b].to(v1.DEVICE), yf_t[b].to(v1.DEVICE)
            opt.zero_grad()
            loss = crit(model(xb), yb)
            loss.backward()
            opt.step()
            model.apply_max_norm()
            step += 1
            run_loss += float(loss) * len(b); run_n += len(b)
            if step % EVAL_EVERY == 0:
                vl = evaluate_now()
                run_loss, run_n = 0.0, 0
                if vl < best - 1e-6:
                    best, best_state, best_step, wait = vl, copy.deepcopy(model.state_dict()), step, 0
                else:
                    wait += 1
                    if wait >= PATIENCE:
                        stop = True
                        break
    model.load_state_dict(best_state)
    info = {"target": target, "fold": fold, "device": str(v1.DEVICE), "dropout": DROPOUT,
            "n_fit": len(fit), "n_val": len(val), "n_test": len(test),
            "fit_pos": int(cls.sum()), "val_pos": int(sum(y[s] for s in val)),
            "trials_fit_total": len(yf), "trials_per_epoch": int(per_subj.sum()),
            "steps_per_epoch": math.ceil(per_subj.sum() / bs), "trials_val": len(yv),
            "class_weight_0": float(weight[0]), "class_weight_1": float(weight[1]),
            "steps_run": step, "epochs_run": epoch, "best_step": best_step,
            "best_step_is_0": best_step == 0, "best_val_loss": best,
            "val_loss_step0": curve[0]["val_loss"], "best_below_ln2": best < LN2,
            "seconds": time.perf_counter() - start}
    oof = None
    if predict_test:
        xt, _, st = v1.stack(test, X, y)
        p = pd.Series(v1.predict(model, z(xt))).groupby(st).mean().to_numpy()
        oof = pd.DataFrame({"subject_id": test, "target": target, "label": [y[s] for s in test],
                            "prob": p, "fold": fold})
    return oof, pd.DataFrame(curve), info


def main(sanity):
    v1.DEVICE, why = v1.pick_device()
    print(why)
    ids, X, labels, folds_moca = v1.load_data()            # 135 Phase 3 subjects, cached epochs
    fpd = pd.read_csv(FEAT / "phase3_folds_pd.csv")
    folds = {"moca": folds_moca,
             "diagnosis": fpd[fpd.repeat == 1].set_index("subject_id")["fold"]}
    assert set(folds["diagnosis"].index) == set(ids)
    print(f"device {v1.DEVICE}; {len(ids)} subjects; dropout {DROPOUT}; <= {PER_SUBJECT} trials per subject "
          f"per epoch; validation every {EVAL_EVERY} steps from step 0")

    run = [(t, 1) for t in ("moca", "diagnosis")] if sanity else \
          [(t, k) for t in ("moca", "diagnosis") for k in range(1, 6)]
    oofs, curves, infos = [], [], []
    for t, k in run:
        oof, curve, info = run_fold(t, k, ids, X, labels[t], folds[t], predict_test=not sanity)
        curves.append(curve); infos.append(info)
        if oof is not None:
            oofs.append(oof)
        print(f"\n{t} fold {k}: best step {info['best_step']} (epoch ~{info['best_step'] / info['steps_per_epoch']:.1f}) "
              f"of {info['steps_run']}; best val loss {info['best_val_loss']:.4f} vs ln 2 = {LN2:.4f} "
              f"({'below' if info['best_below_ln2'] else 'NOT below'}); step-0 val loss {info['val_loss_step0']:.4f}; "
              f"{info['seconds']:.0f} s", flush=True)
        print(curve[["step", "epoch", "train_loss", "val_loss", "val_auc_subject"]].round(4).to_string(index=False))

    suffix = "sanity" if sanity else "full"
    pd.concat(curves).to_csv(TABLES / f"p4b_v2_{suffix}_curves.csv", index=False)
    pd.DataFrame(infos).to_csv(TABLES / f"p4b_v2_{suffix}_log.csv", index=False)
    if not sanity:
        oof = pd.concat(oofs).sort_values(["target", "subject_id"])
        assert oof.groupby("target").subject_id.nunique().eq(135).all()
        priv = REPO / "results" / "private"
        priv.mkdir(parents=True, exist_ok=True)
        oof.to_csv(priv / "p4b_eegnet_v2_oof_labelled.csv", index=False)
        oof.drop(columns="label").to_csv(FEAT / "p4b_eegnet_v2_oof.csv", index=False)
    if sanity:
        d = [i for i in infos if i["target"] == "diagnosis"][0]
        ok = d["best_below_ln2"]
        print(f"\n{'PASS' if ok else 'FAIL'}  diagnosis fold 1: best validation loss {d['best_val_loss']:.4f} "
              f"{'<' if ok else '>='} ln 2 ({LN2:.4f})")
        if not ok:
            print("STOP: the v2 protocol does not learn diagnosis on fold 1; do not run the full v2.")
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sanity", action="store_true")
    main(ap.parse_args().sanity)
