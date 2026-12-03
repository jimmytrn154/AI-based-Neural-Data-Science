"""P4b: EEGNet-8,2 on Simon cue-locked epochs (config.yaml -> phase4.eegnet, pre-specified).

Data   Simon lock-cue epochs, simon_conditions.keep_trials (correct, NOT badEpoch, RT 150-1500 ms),
       64 channels in one fixed order, microvolts. Each epoch is cropped at 500 Hz to
       -0.45 to 1.05 s, resampled to 128 Hz (scipy resample_poly, anti-alias filter only) and
       cropped to -0.2 to 0.8 s (128 samples); the padding keeps resampling edge effects outside
       the window. Cached per subject in results/eegnet_cache/ (git-ignored).
Folds  the 135 Phase 3 subjects, repeat 1 of results/features/phase3_folds.csv. Within each
       fold, 20% of the training subjects (stratified, subject-wise) are the validation set
       for early stopping; z-score statistics come from the remaining fitting subjects only.
Model  EEGNet-8,2 (Lawhern et al. 2018), dropout 0.25, max-norm 1.0 (depthwise) / 0.25 (dense).
Train  trial-level, Adam 1e-3, batch 64, class-weighted cross-entropy, <= 100 epochs,
       early stopping (patience 10) on validation loss, best-epoch weights.
Output subject probability = mean of the subject's trial probabilities.

Writes (no demographics)
  results/features/p4b_eegnet_oof.csv       subject_id, target, prob, fold (no labels: rebuild them
                                            from subjects.csv / phase3_features.csv)
  results/private/p4b_eegnet_oof_labelled.csv   the same plus label (git-ignored, local only)
  results/tables/p4b_training_curves.csv    target, fold, epoch, train_loss, val_loss
  results/tables/p4b_run_log.csv            per fold: subjects, trials, best epoch, seconds

Run from the repo root:
  python scripts/p4b_eegnet.py --sanity           fold 1, MoCA target, checks only
  python scripts/p4b_eegnet.py                    5 folds, MoCA then PD vs control
"""
import argparse
import copy
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from joblib import Parallel, delayed
from scipy.signal import resample_poly
from sklearn.model_selection import StratifiedShuffleSplit

from src import io as pio

cfg = pio.load_config()
E = cfg["phase4"]["eegnet"]
SEED = cfg["random_seed"]
M, T = E["model"], E["training"]
SFREQ = E["data"]["resample_hz"]
CACHE = REPO / "results" / "eegnet_cache"
FEAT, TABLES = REPO / "results" / "features", REPO / "results" / "tables"
DEVICE = torch.device("cpu")                              # set by pick_device() in main()


# ---- data ---------------------------------------------------------------------
def subject_epochs(sid, channels):
    """Kept Simon cue trials of one subject: float32 (n_trials, 64, 128), microvolts."""
    out = CACHE / f"{sid}.npy"
    if out.exists():
        return np.load(out)
    ep = pio.load_epochs(sid, "Simon", "cue", cfg)
    trials = pio.match_trials(ep, pio.load_trials(sid, "Simon", cfg), "cue")
    keep = (trials["beh_accuracy"].eq(1) & ~trials["bad_epoch"]
            & trials["beh_rt"].between(150, 1500)).to_numpy()
    assert ep["srate"] == 500.0 and set(ep["ch_names"]) == set(channels), sid
    order = [ep["ch_names"].index(c) for c in channels]
    t = ep["times"]
    i0 = int(np.argmin(np.abs(t + 450)))                  # -450 ms at 500 Hz
    assert abs(t[i0] + 450) < 1e-6 and len(t) >= i0 + 750
    x = ep["data"][keep][:, order, i0:i0 + 750].astype(np.float64)
    x = resample_poly(x, 32, 125, axis=-1)                # 500 -> 128 Hz: 750 -> 192 samples
    x = x[..., 32:160].astype(np.float32)                 # -200 ms ... 800 ms - 1/128 s
    assert x.shape[1:] == (64, 128)
    CACHE.mkdir(parents=True, exist_ok=True)
    np.save(out, x)
    return x


def load_data():
    feat = pd.read_csv(FEAT / "phase3_features.csv").set_index("subject_id")
    folds = pd.read_csv(FEAT / "phase3_folds.csv")
    folds = folds[folds["repeat"] == 1].set_index("subject_id")["fold"]
    assert set(folds.index) == set(feat.index) and len(feat) == 135
    subj = pio.load_subjects(cfg).set_index("subject_id").loc[feat.index]
    labels = {"moca": feat["target"].astype(int),
              "diagnosis": subj["group"].map({"PD": 1, "Control": 0}).astype(int)}
    channels = pio.load_epochs(feat.index[0], "Simon", "cue", cfg)["ch_names"]
    ids = list(feat.index)
    xs = Parallel(n_jobs=8)(delayed(subject_epochs)(s, channels) for s in ids)
    return ids, dict(zip(ids, xs)), labels, folds


# ---- model --------------------------------------------------------------------
class EEGNet(nn.Module):
    def __init__(self, n_ch=64, n_t=128, F1=M["F1"], D=M["D"], F2=M["F2"],
                 k1=M["temporal_kernel"], k2=M["separable_kernel"], p=M["dropout"]):
        super().__init__()
        p1, p2 = M["pooling"]
        bn = dict(momentum=0.01, eps=1e-3)                # Keras BatchNormalization defaults
        self.block1 = nn.Sequential(
            nn.Conv2d(1, F1, (1, k1), padding="same", bias=False),
            nn.BatchNorm2d(F1, **bn))
        self.depthwise = nn.Conv2d(F1, F1 * D, (n_ch, 1), groups=F1, bias=False)
        self.block2 = nn.Sequential(
            nn.BatchNorm2d(F1 * D, **bn), nn.ELU(), nn.AvgPool2d((1, p1)), nn.Dropout(p),
            nn.Conv2d(F1 * D, F1 * D, (1, k2), padding="same", groups=F1 * D, bias=False),
            nn.Conv2d(F1 * D, F2, 1, bias=False),
            nn.BatchNorm2d(F2, **bn), nn.ELU(), nn.AvgPool2d((1, p2)), nn.Dropout(p))
        self.dense = nn.Linear(F2 * (n_t // (p1 * p2)), 2)

    def forward(self, x):                                 # x: (batch, 64, 128)
        x = self.block2(self.depthwise(self.block1(x.unsqueeze(1))))
        return self.dense(x.flatten(1))

    @torch.no_grad()
    def apply_max_norm(self):
        mn = M["max_norm"]
        w = self.depthwise.weight                         # norm per output filter
        w.copy_(torch.renorm(w, 2, 0, mn["depthwise"]))
        w = self.dense.weight                             # norm per output unit
        w.copy_(torch.renorm(w, 2, 0, mn["dense"]))


# ---- one fold -----------------------------------------------------------------
def stack(ids, X, y):
    """Trials of ``ids``: data, trial labels (the subject's label), subject index per trial."""
    x = np.concatenate([X[s] for s in ids])
    lab = np.concatenate([np.full(len(X[s]), y[s]) for s in ids])
    sub = np.concatenate([np.full(len(X[s]), i) for i, s in enumerate(ids)])
    return x, lab, sub


def mean_loss(model, crit, x, y, bs=512):
    model.eval()
    tot, wsum = 0.0, 0.0
    with torch.no_grad():
        for i in range(0, len(x), bs):
            xb, yb = x[i:i + bs].to(DEVICE), y[i:i + bs].to(DEVICE)
            w = crit.weight[yb]
            tot += float((nn.functional.cross_entropy(model(xb), yb, reduction="none") * w).sum())
            wsum += float(w.sum())
    return tot / wsum                                     # same as the weighted-mean CE


def predict(model, x, bs=512):
    model.eval()
    with torch.no_grad():
        return np.concatenate([torch.softmax(model(x[i:i + bs].to(DEVICE)), 1)[:, 1].cpu().numpy()
                               for i in range(0, len(x), bs)])


def run_fold(target, fold, ids, X, y, folds, verbose=False):
    test = [s for s in ids if folds[s] == fold]
    train = [s for s in ids if folds[s] != fold]
    ytr = np.array([y[s] for s in train])
    sss = StratifiedShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
    fit_i, val_i = next(sss.split(np.zeros(len(train)), ytr))
    fit, val = [train[i] for i in fit_i], [train[i] for i in val_i]
    assert not (set(fit) & set(val)) and not (set(fit) & set(test)) and not (set(val) & set(test))
    assert len(fit) + len(val) + len(test) == len(ids)

    xf, yf, _ = stack(fit, X, y)
    xv, yv, _ = stack(val, X, y)
    xt, _, st = stack(test, X, y)
    mu = xf.mean(axis=(0, 2), keepdims=True)              # per channel, fitting subjects only
    sd = xf.std(axis=(0, 2), keepdims=True)
    z = lambda a: torch.from_numpy(((a - mu) / sd).astype(np.float32))
    xf_t, xv_t, xt_t = z(xf), z(xv), z(xt)
    yf_t, yv_t = torch.from_numpy(yf).long(), torch.from_numpy(yv).long()

    n_c = np.bincount(yf, minlength=2)
    weight = torch.tensor(len(yf) / (2 * n_c), dtype=torch.float32, device=DEVICE)
    crit = nn.CrossEntropyLoss(weight=weight)

    torch.manual_seed(SEED)
    np.random.seed(SEED)
    gen = torch.Generator().manual_seed(SEED)
    model = EEGNet().to(DEVICE)
    opt = torch.optim.Adam(model.parameters(), lr=T["learning_rate"])
    bs, best, best_state, best_ep, wait, curve = T["batch_size"], np.inf, None, 0, 0, []
    start = time.perf_counter()
    for ep in range(1, T["max_epochs"] + 1):
        model.train()
        perm = torch.randperm(len(xf_t), generator=gen)
        tot = 0.0
        for i in range(0, len(perm), bs):
            b = perm[i:i + bs]
            xb, yb = xf_t[b].to(DEVICE), yf_t[b].to(DEVICE)
            opt.zero_grad()
            loss = crit(model(xb), yb)
            loss.backward()
            opt.step()
            model.apply_max_norm()
            tot += float(loss) * len(b)
        vl = mean_loss(model, crit, xv_t, yv_t)
        curve.append({"target": target, "fold": fold, "epoch": ep,
                      "train_loss": tot / len(perm), "val_loss": vl})
        if verbose:
            print(f"  epoch {ep:3d}  train {tot / len(perm):.4f}  val {vl:.4f}", flush=True)
        if vl < best - 1e-6:
            best, best_state, best_ep, wait = vl, copy.deepcopy(model.state_dict()), ep, 0
        else:
            wait += 1
            if wait >= 10:                                # early_stopping patience
                break
    model.load_state_dict(best_state)
    p_trial = predict(model, xt_t)
    prob = pd.Series(p_trial).groupby(st).mean().to_numpy()
    oof = pd.DataFrame({"subject_id": test, "target": target, "label": [y[s] for s in test],
                        "prob": prob, "fold": fold})
    info = {"target": target, "fold": fold, "device": str(DEVICE),
            "n_fit": len(fit), "n_val": len(val), "n_test": len(test),
            "fit_pos": int(sum(y[s] for s in fit)), "val_pos": int(sum(y[s] for s in val)),
            "test_pos": int(sum(y[s] for s in test)),
            "trials_fit": len(xf), "trials_val": len(xv), "trials_test": len(xt),
            "trials_fit_pos_frac": float(yf.mean()), "class_weight_0": float(weight[0]),
            "class_weight_1": float(weight[1]), "epochs_run": ep, "best_epoch": best_ep,
            "best_val_loss": best, "seconds": time.perf_counter() - start,
            "fit_ids": fit, "val_ids": val, "test_ids": test}
    return oof, pd.DataFrame(curve), info


def pick_device():
    """MPS if available AND its gradients match CPU (eval mode, one random batch); else CPU.

    Dec 2: torch 2.5.1 on MPS gave wrong gradients for this model (relative error ~1 in the
    convolution weights; the model could not overfit 6 subjects on MPS but reached 100% train
    accuracy on CPU), so the config's CPU fallback applies.
    """
    if not torch.backends.mps.is_available():
        return torch.device("cpu"), "MPS not available"
    torch.manual_seed(0)
    x, y = torch.randn(64, 64, 128), torch.randint(0, 2, (64,))
    ref = EEGNet()
    mps = copy.deepcopy(ref).to("mps")
    for m, dev in ((ref, "cpu"), (mps, "mps")):
        m.eval()
        nn.functional.cross_entropy(m(x.to(dev)), y.to(dev)).backward()
    err = max(float((a.grad - b.grad.cpu()).abs().max() / (a.grad.abs().max() + 1e-12))
              for a, b in zip(ref.parameters(), mps.parameters()))
    if err < 1e-2:
        return torch.device("mps"), f"MPS gradient check passed (max relative error {err:.1e})"
    return torch.device("cpu"), f"MPS gradient check FAILED (max relative error {err:.2f}): CPU fallback"


def main(sanity):
    global DEVICE
    DEVICE, why = pick_device()
    print(why)
    t0 = time.perf_counter()
    ids, X, labels, folds = load_data()
    n_tr = pd.Series({s: len(X[s]) for s in ids})
    print(f"device {DEVICE}; data loaded in {time.perf_counter() - t0:.0f} s; "
          f"trials per subject min {n_tr.min()}, median {n_tr.median():.0f}, max {n_tr.max()}, "
          f"total {n_tr.sum()}")
    if sanity:
        oof, curve, info = run_fold("moca", 1, ids, X, labels["moca"], folds, verbose=True)
        ids_sets = [set(info[k]) for k in ("fit_ids", "val_ids", "test_ids")]
        tl = curve["train_loss"].to_numpy()
        checks = {
            "training loss decreases (last-5-epoch mean < epoch 1)": tl[-5:].mean() < tl[0],
            "no subject_id in two splits": all(not (a & b) for i, a in enumerate(ids_sets)
                                               for b in ids_sets[i + 1:]),
            "fit + val + test = 135": sum(map(len, ids_sets)) == 135,
            "test subjects = fold 1 of repeat 1": ids_sets[2] == set(folds[folds == 1].index),
        }
        print({k: v for k, v in info.items() if not k.endswith("_ids")})
        print(f"train loss epoch 1 {tl[0]:.4f} -> last {tl[-1]:.4f}; min {tl.min():.4f}; "
              f"{len(oof)} test subjects predicted")
        for k, v in checks.items():
            print(f"{'PASS' if v else 'FAIL'}  {k}")
        sys.exit(0 if all(checks.values()) else 1)

    oofs, curves, infos = [], [], []
    for target in ("moca", "diagnosis"):
        for fold in range(1, 6):
            oof, curve, info = run_fold(target, fold, ids, X, labels[target], folds)
            print(f"{target} fold {fold}: best epoch {info['best_epoch']}/{info['epochs_run']}, "
                  f"{info['seconds']:.0f} s", flush=True)
            oofs.append(oof); curves.append(curve)
            infos.append({k: v for k, v in info.items() if not k.endswith("_ids")})
    oof = pd.concat(oofs).sort_values(["target", "subject_id"])
    assert oof.groupby("target").subject_id.nunique().eq(135).all()
    priv = REPO / "results" / "private"
    priv.mkdir(parents=True, exist_ok=True)
    oof.to_csv(priv / "p4b_eegnet_oof_labelled.csv", index=False)          # git-ignored
    oof.drop(columns="label").to_csv(FEAT / "p4b_eegnet_oof.csv", index=False)
    pd.concat(curves).to_csv(TABLES / "p4b_training_curves.csv", index=False)
    log = pd.DataFrame(infos)
    log.to_csv(TABLES / "p4b_run_log.csv", index=False)
    print(log[["target", "fold", "n_fit", "n_val", "n_test", "best_epoch", "epochs_run", "seconds"]])
    print(f"total {(time.perf_counter() - t0) / 60:.1f} min")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sanity", action="store_true")
    main(ap.parse_args().sanity)
