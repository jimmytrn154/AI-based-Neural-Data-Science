"""Exploratory B (Dec 6, added after the main results): LaBraM-Base frozen linear probe.

Model: LaBraM-Base (Jiang, Zhao & Lu, ICLR 2024), official weights checkpoints/labram-base.pth
from github.com/935963004/LaBraM at commit c431221 (cloned to external/LaBraM, git-ignored).
Chosen over CBraMod because LaBraM takes channels by name (10-10 vocabulary, so our 64-channel
caps map explicitly) and was pretrained on many multi-channel datasets; CBraMod's released
weights were pretrained on 19-channel TUEG only and are channel-agnostic.

No fine-tuning: the encoder is frozen and run in eval mode on CPU (torch.no_grad).
Encoder settings as the official TUAB fine-tuning command: abs_pos_emb, no relative position
bias, no qkv bias, layer_scale_init 0.1, mean pooling. The pretrained student weights load
with no shape mismatch; the pretrained final LayerNorm ('norm') is copied into the pooling
LayerNorm ('fc_norm'), so every parameter used is pretrained.

Input (LaBraM README / dataset_maker / engine_for_finetuning.py):
  continuous Rest recording (desc-clean .set, 500 Hz, average reference), channels mapped by
  name to LaBraM's standard_1020 list (62 of 64; I1 and I2 are not in it); band-pass
  0.1-75 Hz and a 60 Hz notch (LaBraM uses 50 Hz for its own line frequency; these US
  recordings have 60 Hz mains), each filtered separately between EEGLAB 'boundary'
  annotations; resample to 200 Hz; microvolts / 100 (engine_for_finetuning.py).
  Non-overlapping 4 s windows (the model's documented 64-electrode example: [B, 64, 4, 200]),
  never crossing a boundary; shape [windows, 62, 4, 200].
Embedding: pretrained-normalised patch tokens averaged over tokens, then over windows ->
one 200-d vector per subject.

Probe: as scripts/phase3_models.py on the subject embeddings, with PCA inside folds:
StandardScaler -> PCA(20, whitened) -> L2 logistic, C by inner stratified 3-fold CV on ROC AUC;
Phase 3 folds, repeat 1 and all 20 repeats; AUC and Brier with 2000-resample bootstrap CIs
(the same resamples as for EEG_LogReg / M0 / EEGNet on the same 135); delta AUC LaBraM -
EEG_LogReg with the paired bootstrap CI. Comparators are refitted as in
scripts/exploratory_spectral.py (identical to the committed Phase 3 / 4b numbers).

Writes
  results/exploratory/labram_embeddings.npz   per-subject embeddings (local cache, git-ignored)
  results/exploratory/foundation_probe.csv    aggregate metrics only, no labels
Run from the repo root:  python scripts/exploratory_foundation.py
"""
import subprocess
import sys
import time
import types
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import mne
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src import io as pio

cfg = pio.load_config()
SEED = cfg["random_seed"]
C_GRID = np.logspace(-3, 3, 13)
N_BOOT = 2000
N_PCA = 20
WIN_S, SFREQ = 4, 200
FEAT = REPO / "results" / "features"
OUT = REPO / "results" / "exploratory"
LABRAM = REPO / "external" / "LaBraM"
LABRAM_COMMIT = "c431221e6cfd23dbfa9950e0180682fb322b0548"
EMB_FILE = OUT / "labram_embeddings.npz"
EEG_LOGREG = ["rest_cov_E", "rest_cov_B", "simon_minus_rest_cov_E",
              "simon_conflict_n2_C", "simon_conflict_theta_E"]
torch.manual_seed(SEED)
torch.set_num_threads(max(1, torch.get_num_threads()))
mne.set_log_level("ERROR")


# ---- LaBraM code and weights (official repo, pinned commit) --------------------------------
if not LABRAM.exists():
    subprocess.run(["git", "clone", "-q", "https://github.com/935963004/LaBraM.git", str(LABRAM)], check=True)
head = subprocess.run(["git", "-C", str(LABRAM), "rev-parse", "HEAD"], capture_output=True,
                      text=True, check=True).stdout.strip()
assert head == LABRAM_COMMIT, f"LaBraM at {head}, expected {LABRAM_COMMIT}"

# modeling_finetune.py imports four helpers from timm (not installed here). At inference only
# trunc_normal_ (init, overwritten by the weights) and a no-op drop_path are touched.
_layers = types.ModuleType("timm.models.layers")
_layers.drop_path = lambda x, drop_prob=0.0, training=False: x
_layers.to_2tuple = lambda x: x if isinstance(x, tuple) else (x, x)
_layers.trunc_normal_ = nn.init.trunc_normal_
_registry = types.ModuleType("timm.models.registry")
_registry.register_model = lambda f: f
sys.modules.update({"timm": types.ModuleType("timm"), "timm.models": types.ModuleType("timm.models"),
                    "timm.models.layers": _layers, "timm.models.registry": _registry})
sys.path.insert(0, str(LABRAM))
import modeling_finetune  # noqa: E402

# LaBraM channel vocabulary, read from utils.py without importing it (training-only imports)
import ast  # noqa: E402
_tree = ast.parse((LABRAM / "utils.py").read_text())
standard_1020 = next(ast.literal_eval(n.value) for n in _tree.body if isinstance(n, ast.Assign)
                     and getattr(n.targets[0], "id", "") == "standard_1020")


def load_encoder():
    m = modeling_finetune.labram_base_patch200_200(
        num_classes=0, use_mean_pooling=True, use_rel_pos_bias=False, use_abs_pos_emb=True,
        init_values=0.1, qkv_bias=False)
    ck = torch.load(LABRAM / "checkpoints" / "labram-base.pth", map_location="cpu", weights_only=False)
    stu = {k[len("student."):]: v for k, v in ck["model"].items() if k.startswith("student.")}
    own = m.state_dict()
    bad = [k for k in stu if k in own and stu[k].shape != own[k].shape]
    assert not bad, f"shape mismatch: {bad}"
    stu["fc_norm.weight"], stu["fc_norm.bias"] = stu.pop("norm.weight"), stu.pop("norm.bias")
    res = m.load_state_dict({k: v for k, v in stu.items() if k in own}, strict=False)
    assert not res.missing_keys, f"missing pretrained weights: {res.missing_keys}"
    m.eval()
    for p in m.parameters():
        p.requires_grad_(False)
    return m


def windows(raw):
    """[n_windows, n_channels, 4, 200] in units of 100 uV, no window crossing a boundary."""
    raw = raw.copy()
    raw.filter(0.1, 75.0, skip_by_annotation=("edge", "boundary", "bad_acq_skip"))
    raw.notch_filter(60.0, skip_by_annotation=("edge", "boundary", "bad_acq_skip"))
    raw.resample(SFREQ)
    x = raw.get_data(units="uV") / 100.0
    cuts = [0] + sorted({int(round((a["onset"] - raw.first_time) * SFREQ))
                         for a in raw.annotations if a["description"] in ("boundary", "edge")}) + [x.shape[1]]
    n = WIN_S * SFREQ
    out = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        for s in range(a, b - n + 1, n):
            out.append(x[:, s:s + n])
    w = np.stack(out).astype(np.float32)
    return w.reshape(len(w), w.shape[1], WIN_S, SFREQ)


feat = pd.read_csv(FEAT / "phase3_features.csv").set_index("subject_id")
ids = list(feat.index)

if EMB_FILE.exists() and list(np.load(EMB_FILE, allow_pickle=False)["subject_id"]) == ids:
    z = np.load(EMB_FILE, allow_pickle=False)
    emb, n_win, mapped = z["embedding"], z["n_windows"], list(z["channels"])
    print(f"embeddings read from {EMB_FILE.relative_to(REPO)}")
else:
    enc = load_encoder()
    emb, n_win, t0 = [], [], time.time()
    mapped = None
    for i, s in enumerate(ids):
        raw = pio.load_continuous(s, "Rest", cfg)
        keep = [c for c in raw.ch_names if c.upper() in standard_1020]
        if mapped is None:
            mapped = keep
            print(f"channels mapped to LaBraM: {len(keep)} of {len(raw.ch_names)}; not in its list: "
                  f"{[c for c in raw.ch_names if c not in keep]}")
        assert keep == mapped, f"{s}: channel set differs"
        raw.pick(keep)
        w = torch.from_numpy(windows(raw))
        chans = [0] + [standard_1020.index(c.upper()) + 1 for c in keep]   # utils.get_input_chans
        with torch.no_grad():
            tok = torch.cat([enc.forward_features(w[j:j + 32], input_chans=chans, return_patch_tokens=True)
                             for j in range(0, len(w), 32)])
        e = tok.mean(dim=1).mean(dim=0).numpy()
        assert np.isfinite(e).all(), s
        emb.append(e); n_win.append(len(w))
        if i % 15 == 0:
            print(f"  {i + 1}/{len(ids)} {s}: {len(w)} windows  ({time.time() - t0:.0f} s)")
    emb, n_win = np.stack(emb), np.array(n_win)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez(EMB_FILE, subject_id=np.array(ids), embedding=emb, n_windows=n_win, channels=np.array(mapped))
print(f"embedding {emb.shape}; windows per subject median {np.median(n_win):.0f} "
      f"(range {n_win.min()}-{n_win.max()}); {len(mapped)} channels")

# ---- probe -------------------------------------------------------------------------------
folds = pd.read_csv(FEAT / "phase3_folds.csv")
subj = pio.load_subjects(cfg).set_index("subject_id").loc[ids]
X = pd.DataFrame(emb, index=ids, columns=[f"e{i}" for i in range(emb.shape[1])])
data = feat.join(X)
data["age"] = subj["age"].astype(float)
data["sex"] = subj["gender"].map({"M": 1, "F": 0})
data["group"] = subj["group"].map({"PD": 1, "Control": 0})
y_all = {"moca": data["target"].astype(int), "diagnosis": data["group"].astype(int)}
M0 = {"moca": ["age", "sex", "group"], "diagnosis": ["age", "sex"]}
eegnet = pd.read_csv(FEAT / "p4b_eegnet_oof.csv")


def make_model(pca):
    steps = [("scale", StandardScaler())]
    if pca:
        steps += [("pca", PCA(n_components=N_PCA, whiten=True, random_state=SEED))]
    steps += [("clf", LogisticRegression(penalty="l2", solver="lbfgs", max_iter=10000))]
    inner = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEED)
    return GridSearchCV(Pipeline(steps), {"clf__C": C_GRID}, scoring="roc_auc", cv=inner)


def run_cv(cols, target, pca=False):
    pos = {s: i for i, s in enumerate(ids)}
    oof = np.full((folds["repeat"].nunique(), len(ids)), np.nan)
    for (r, k), fr in folds.groupby(["repeat", "fold"]):
        test = fr["subject_id"].to_numpy()
        train = folds.loc[(folds["repeat"] == r) & (folds["fold"] != k), "subject_id"].to_numpy()
        # warnings silenced: convergence notes from the C grid, and the spurious "divide by zero /
        # overflow in matmul" RuntimeWarnings of Apple Accelerate BLAS (numpy 2.x) in PCA.transform;
        # checked Dec 6: transform equals a BLAS-free einsum to 2e-15 and all values are finite.
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = make_model(pca).fit(data.loc[train, cols], target.loc[train])
            oof[r - 1, [pos[s] for s in test]] = m.predict_proba(data.loc[test, cols])[:, 1]
    assert not np.isnan(oof).any()
    return oof


def boot_idx(yv):
    rng, out = np.random.default_rng(SEED), []
    while len(out) < N_BOOT:
        i = rng.integers(0, len(yv), len(yv))
        if yv[i].min() != yv[i].max():
            out.append(i)
    return out


rows = []
for t in ("moca", "diagnosis"):
    yv = y_all[t].to_numpy()
    idx = boot_idx(yv)
    models = {"LaBraM_probe": (list(X.columns), True), "EEG_LogReg": (EEG_LOGREG, False), "M0": (M0[t], False)}
    probs = {}
    for m, (cols, pca) in models.items():
        oof = run_cv(cols, y_all[t], pca)
        probs[(m, "repeat 1")] = oof[0]
        probs[(m, "20 repeats, averaged probabilities")] = oof.mean(0)
        aucs = [roc_auc_score(yv, o) for o in oof]
        rows.append({"target": t, "model": m, "folds": "20 repeats, mean over repeats", "n": len(ids),
                     "n_pos": int(yv.sum()), "n_features": N_PCA if pca else len(cols),
                     "auc": np.mean(aucs), "auc_ci_low": np.percentile(aucs, 2.5),
                     "auc_ci_high": np.percentile(aucs, 97.5),
                     "brier": np.mean([brier_score_loss(yv, o) for o in oof]),
                     "note": "CI = 2.5-97.5% of the 20 repeat AUCs"})
    probs[("EEGNet", "repeat 1")] = eegnet[eegnet.target == t].set_index("subject_id").loc[ids, "prob"].to_numpy()
    for (m, fl), p in probs.items():
        auc_b = [roc_auc_score(yv[i], p[i]) for i in idx]
        bri_b = [brier_score_loss(yv[i], p[i]) for i in idx]
        rows.append({"target": t, "model": m, "folds": fl, "n": len(ids), "n_pos": int(yv.sum()),
                     "n_features": (N_PCA if m == "LaBraM_probe" else len(models[m][0])) if m in models else np.nan,
                     "auc": roc_auc_score(yv, p), "auc_ci_low": np.percentile(auc_b, 2.5),
                     "auc_ci_high": np.percentile(auc_b, 97.5),
                     "brier": brier_score_loss(yv, p), "brier_ci_low": np.percentile(bri_b, 2.5),
                     "brier_ci_high": np.percentile(bri_b, 97.5),
                     "note": "200-d embedding, PCA(20) inside folds" if m == "LaBraM_probe" else ""})
    for fl in ("repeat 1", "20 repeats, averaged probabilities"):
        a, b = probs[("LaBraM_probe", fl)], probs[("EEG_LogReg", fl)]
        d = [roc_auc_score(yv[i], a[i]) - roc_auc_score(yv[i], b[i]) for i in idx]
        rows.append({"target": t, "model": "delta LaBraM_probe - EEG_LogReg", "folds": fl, "n": len(ids),
                     "n_pos": int(yv.sum()), "auc": roc_auc_score(yv, a) - roc_auc_score(yv, b),
                     "auc_ci_low": np.percentile(d, 2.5), "auc_ci_high": np.percentile(d, 97.5)})

out = pd.DataFrame(rows)
out.to_csv(OUT / "foundation_probe.csv", index=False)
pd.set_option("display.width", 220)
print(out.drop(columns=["note"]).round(3).to_string(index=False))
