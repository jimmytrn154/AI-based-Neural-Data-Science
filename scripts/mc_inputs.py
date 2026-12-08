"""Model comparison, matched inputs (Dec 9): inputs for the deep models on the same 62 channels.

62 channels = the LaBraM-mapped list in results/exploratory/labram_embeddings.npz (the 64 caps
minus I1 and I2, which LaBraM's 10-10 vocabulary lacks), in that order, for every deep model.

1. Rest windows for EEGNet (results/eegnet_cache_rest/<subject>.npy, float32 [windows, 62, 512],
   microvolts, git-ignored): exactly the LaBraM probe's windows (scripts/exploratory_foundation.py
   `windows`): 0.1-75 Hz band-pass and 60 Hz notch, each filtered between EEGLAB 'boundary'
   annotations, resampled to 200 Hz, non-overlapping 4-s windows never crossing a boundary. The
   200 Hz signal is then resampled to 128 Hz (scipy resample_poly 16/25) and each window is cut
   at the same start time (start sample x 0.64, rounded: <= 4 ms offset), 512 samples. Window
   counts are checked against the LaBraM file for every subject.
2. LaBraM-Base embeddings of Simon cue epochs (results/exploratory/labram_simon_embeddings.npz,
   git-ignored): Simon lock-cue epochs, trials as simon_conditions.keep_trials (correct, NOT
   badEpoch, RT 150-1500 ms; the same trials as EEGNet), 62 channels. On each -1.0 to 2.5 s epoch
   (500 Hz): 60 Hz notch and 75 Hz low-pass (zero-phase IIR; LaBraM's 0.1 Hz high-pass cannot
   be applied to a 3.5-s epoch: the distributed epochs come from the cleaned continuous data and
   carry the -200 to 0 ms baseline subtraction), resampled to 200 Hz, cropped to -0.2 to 0.8 s
   = 200 samples = exactly one LaBraM patch per channel (input [trials, 62, 1, 200]; no padding),
   microvolts / 100. Encoder as the Rest probe (frozen, eval, CPU); embedding = patch tokens
   averaged over the 62 tokens, then over trials -> one 200-d vector per subject.

Run from the repo root:  python scripts/mc_inputs.py
"""
import ast
import subprocess
import sys
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import h5py
import mne
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from joblib import Parallel, delayed
from scipy.signal import resample_poly

from src import io as pio

cfg = pio.load_config()
SEED = cfg["random_seed"]
mne.set_log_level("ERROR")
LABRAM = REPO / "external" / "LaBraM"
LABRAM_COMMIT = "c431221e6cfd23dbfa9950e0180682fb322b0548"
REST_EMB = REPO / "results" / "exploratory" / "labram_embeddings.npz"
SIMON_EMB = REPO / "results" / "exploratory" / "labram_simon_embeddings.npz"
REST_CACHE = REPO / "results" / "eegnet_cache_rest"

z = np.load(REST_EMB, allow_pickle=False)
CH62 = [str(c) for c in z["channels"]]
assert len(CH62) == 62 and not {"I1", "I2"} & set(CH62)
ids = list(pd.read_csv(REPO / "results" / "features" / "phase3_features.csv").subject_id)
assert list(z["subject_id"]) == ids
N_WIN_LABRAM = dict(zip(ids, z["n_windows"]))


# ---- 1. Rest windows for EEGNet --------------------------------------------------------------
def rest_windows(sid):
    out = REST_CACHE / f"{sid}.npy"
    if out.exists():
        return sid, int(np.load(out, mmap_mode="r").shape[0])
    raw = pio.load_continuous(sid, "Rest", cfg)
    raw.pick(CH62)                                         # same order as the LaBraM file
    assert raw.ch_names == CH62, sid
    raw.filter(0.1, 75.0, skip_by_annotation=("edge", "boundary", "bad_acq_skip"))
    raw.notch_filter(60.0, skip_by_annotation=("edge", "boundary", "bad_acq_skip"))
    raw.resample(200)
    x200 = raw.get_data(units="uV")
    cuts = [0] + sorted({int(round((a["onset"] - raw.first_time) * 200))
                         for a in raw.annotations if a["description"] in ("boundary", "edge")}) + [x200.shape[1]]
    starts = [s for a, b in zip(cuts[:-1], cuts[1:]) for s in range(a, b - 800 + 1, 800)]
    x128 = resample_poly(x200, 16, 25, axis=1)
    w = []
    for s in starts:
        i = int(round(s * 0.64))
        i = min(i, x128.shape[1] - 512)
        w.append(x128[:, i:i + 512])
    w = np.stack(w).astype(np.float32)
    REST_CACHE.mkdir(parents=True, exist_ok=True)
    np.save(out, w)
    return sid, len(w)


# ---- 2. LaBraM Simon embeddings --------------------------------------------------------------
def load_encoder():
    """As scripts/exploratory_foundation.py (load_encoder and the timm stubs), pinned commit."""
    head = subprocess.run(["git", "-C", str(LABRAM), "rev-parse", "HEAD"], capture_output=True,
                          text=True, check=True).stdout.strip()
    assert head == LABRAM_COMMIT, head
    layers = types.ModuleType("timm.models.layers")
    layers.drop_path = lambda x, drop_prob=0.0, training=False: x
    layers.to_2tuple = lambda x: x if isinstance(x, tuple) else (x, x)
    layers.trunc_normal_ = nn.init.trunc_normal_
    registry = types.ModuleType("timm.models.registry")
    registry.register_model = lambda f: f
    sys.modules.update({"timm": types.ModuleType("timm"), "timm.models": types.ModuleType("timm.models"),
                        "timm.models.layers": layers, "timm.models.registry": registry})
    sys.path.insert(0, str(LABRAM))
    import modeling_finetune
    tree = ast.parse((LABRAM / "utils.py").read_text())
    std1020 = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                   and getattr(n.targets[0], "id", "") == "standard_1020")
    m = modeling_finetune.labram_base_patch200_200(
        num_classes=0, use_mean_pooling=True, use_rel_pos_bias=False, use_abs_pos_emb=True,
        init_values=0.1, qkv_bias=False)
    ck = torch.load(LABRAM / "checkpoints" / "labram-base.pth", map_location="cpu", weights_only=False)
    stu = {k[len("student."):]: v for k, v in ck["model"].items() if k.startswith("student.")}
    own = m.state_dict()
    assert not [k for k in stu if k in own and stu[k].shape != own[k].shape]
    stu["fc_norm.weight"], stu["fc_norm.bias"] = stu.pop("norm.weight"), stu.pop("norm.bias")
    res = m.load_state_dict({k: v for k, v in stu.items() if k in own}, strict=False)
    assert not res.missing_keys, res.missing_keys
    m.eval()
    for p in m.parameters():
        p.requires_grad_(False)
    chans = [0] + [std1020.index(c.upper()) + 1 for c in CH62]   # utils.get_input_chans
    return m, chans


def simon_patches(sid):
    """Kept Simon cue trials as [trials, 62, 1, 200] in units of 100 uV."""
    trials = pio.load_trials(sid, "Simon", cfg)
    with h5py.File(pio.epochs_path(sid, "Simon", "cue", cfg), "r") as f:
        lab = pio._read_cellstr(f, f["labels"])
        bad = np.asarray(f["badEpoch"]).ravel().astype(bool)
        t = np.asarray(f["times"]).ravel()
        assert float(np.asarray(f["srate"]).squeeze()) == 500.0 and abs(t[0] + 1000) < 1e-6
        keep = (trials["beh_accuracy"].eq(1) & ~pd.Series(bad) & trials["beh_rt"].between(150, 1500)).to_numpy()
        x = np.asarray(f["data"])[keep][:, :, [lab.index(c) for c in CH62]].transpose(0, 2, 1).astype(np.float64)
    assert len(trials) == len(bad), sid
    x = mne.filter.notch_filter(x, 500.0, 60.0, method="iir", verbose=False)
    x = mne.filter.filter_data(x, 500.0, None, 75.0, method="iir", verbose=False)
    x = resample_poly(x, 2, 5, axis=-1)                    # 500 -> 200 Hz; sample k at -1.0 + k/200 s
    x = x[..., 160:360] / 100.0                            # -0.2 ... 0.8 - 1/200 s
    assert x.shape[1:] == (62, 200)
    return x[:, :, None, :].astype(np.float32)


if __name__ == "__main__":
    res = Parallel(n_jobs=6)(delayed(rest_windows)(s) for s in ids)
    n = dict(res)
    mism = {s: (n[s], int(N_WIN_LABRAM[s])) for s in ids if n[s] != N_WIN_LABRAM[s]}
    print(f"Rest windows for EEGNet: {sum(n.values())} windows, per subject {min(n.values())}-{max(n.values())}; "
          f"subjects whose count differs from the LaBraM probe: {len(mism)} {mism}")
    assert not mism

    if SIMON_EMB.exists() and list(np.load(SIMON_EMB)["subject_id"]) == ids:
        print(f"{SIMON_EMB.relative_to(REPO)} exists; not recomputed")
    else:
        enc, chans = load_encoder()
        torch.manual_seed(SEED)
        emb, n_tr = [], []
        for i, s in enumerate(ids):
            w = torch.from_numpy(simon_patches(s))
            with torch.no_grad():
                tok = torch.cat([enc.forward_features(w[j:j + 128], input_chans=chans, return_patch_tokens=True)
                                 for j in range(0, len(w), 128)])
            e = tok.mean(dim=1).mean(dim=0).numpy()
            assert np.isfinite(e).all(), s
            emb.append(e); n_tr.append(len(w))
            if i % 20 == 0:
                print(f"  {i + 1}/{len(ids)} {s}: {len(w)} trials", flush=True)
        np.savez(SIMON_EMB, subject_id=np.array(ids), embedding=np.stack(emb), n_trials=np.array(n_tr),
                 channels=np.array(CH62))
        print(f"LaBraM Simon embeddings {np.stack(emb).shape}; trials per subject {min(n_tr)}-{max(n_tr)}")
