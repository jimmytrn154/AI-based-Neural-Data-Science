"""Diagnostics (Dec 9): positive control for cognition, cue-evoked midfrontal delta/theta at Cz.

Singh et al. 2023, JNNP 94:945 (doi 10.1136/jnnp-2022-330154), same Iowa cohort. Their method
(Methods, "EEG Recordings"): single-trial complex Morlet wavelets, 1-50 Hz in 50 log-spaced
steps with 3-10 cycles (log-spaced), power = |analytic|^2, dB relative to the mean power from
-0.3 to -0.2 s before the cue, per frequency; delta 1-4 Hz, theta 4-7 Hz. Simon tf-ROI 0.4-0.75 s
after the cue. Their r = 0.34 with MoCA (within PD) is for PC1 of RT + delta/theta features
across all three tasks, not the Simon delta alone; Simon delta showed a main effect of cognitive
group (PD / PD-MCI / PDD) with eta^2 = 0.12.

Here: Simon lock-cue epochs, Cz, trials as simon_conditions.keep_trials (correct, NOT badEpoch,
RT 150-1500 ms), both conditions pooled. Frequencies of their grid up to 7 Hz; each trial is
mirror-padded by 1.5 s on both sides before convolution (edge effects for the 1 Hz wavelet).
Windows: 0-0.5 s (as requested in the diagnostic brief) and 0.4-0.75 s (the paper's Simon ROI).
Also "evoked" power (wavelet power of the trial-averaged ERP), same baseline and windows.

Output: stdout and results/diagnostics/cz_delta_theta.csv (git-ignored, contains MoCA).
Run from the repo root:  python scripts/diagnostics/moca_positive_control.py
"""
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import h5py
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from mne.time_frequency import tfr_array_morlet
from scipy import stats

from src import io as pio

warnings.filterwarnings("ignore")
cfg = pio.load_config()
OUT = REPO / "results" / "diagnostics"
OUT.mkdir(parents=True, exist_ok=True)
SF = 500.0
FREQS_ALL = np.logspace(np.log10(1), np.log10(50), 50)
CYC_ALL = np.logspace(np.log10(3), np.log10(10), 50)
SEL = FREQS_ALL <= 7.0
FREQS, CYC = FREQS_ALL[SEL], CYC_ALL[SEL]
PAD = int(1.5 * SF)
DECIM = 5
BANDS = {"delta": (1.0, 4.0), "theta": (4.0, 7.0)}
WINDOWS = {"0-500ms": (0.0, 0.5), "400-750ms": (0.4, 0.75)}
BASE = (-0.3, -0.2)


def subject_power(sid):
    tr = pio.load_trials(sid, "Simon", cfg)
    with h5py.File(pio.epochs_path(sid, "Simon", "cue", cfg), "r") as f:
        ch = pio._read_cellstr(f, f["labels"])
        x = np.asarray(f["data"][:, :, ch.index("Cz")], dtype=np.float64)       # (trials, time), uV
        t = np.asarray(f["times"]).ravel() / 1000.0
        bad = np.asarray(f["badEpoch"]).ravel().astype(bool)
        assert float(np.asarray(f["srate"]).squeeze()) == SF
    if len(tr) != len(bad):
        return {"subject_id": sid, "n_trials": 0}
    keep = (tr["beh_accuracy"].eq(1) & ~pd.Series(bad) & tr["beh_rt"].between(150, 1500)).to_numpy()
    x = x[keep]
    if len(x) < 20:
        return {"subject_id": sid, "n_trials": int(len(x))}
    xp = np.pad(x, ((0, 0), (PAD, PAD)), mode="reflect")
    out = {"subject_id": sid, "n_trials": int(len(x))}
    for kind, arr in (("total", xp[:, None, :]), ("evoked", xp.mean(0)[None, None, :])):
        pw = tfr_array_morlet(arr, SF, FREQS, n_cycles=CYC, output="power", decim=DECIM, n_jobs=1, verbose=False)
        pw = pw.mean(0)[0][:, PAD // DECIM: PAD // DECIM + len(t[::DECIM])]   # (freq, time), trial mean
        tt = t[::DECIM][: pw.shape[1]]
        b = pw[:, (tt >= BASE[0]) & (tt <= BASE[1])].mean(1, keepdims=True)
        db = 10 * np.log10(pw / b)
        for bn, (flo, fhi) in BANDS.items():
            fm = (FREQS >= flo) & (FREQS <= fhi)
            for wn, (a, z) in WINDOWS.items():
                tm = (tt >= a) & (tt <= z)
                out[f"{kind}_{bn}_{wn}_db"] = float(db[np.ix_(fm, tm)].mean())
                out[f"{kind}_{bn}_{wn}_log10abs"] = float(np.log10(pw[np.ix_(fm, tm)].mean()))
    return out


def partial_spearman(x, y, c):
    rx, ry, rc = (stats.rankdata(a) for a in (x, y, c))
    A = np.c_[np.ones_like(rc), rc]
    ex = rx - A @ np.linalg.lstsq(A, rx, rcond=None)[0]
    ey = ry - A @ np.linalg.lstsq(A, ry, rcond=None)[0]
    r = np.corrcoef(ex, ey)[0, 1]
    df = len(x) - 3
    return r, 2 * stats.t.sf(abs(r * np.sqrt(df / (1 - r * r))), df)


subj = pio.load_subjects(cfg).set_index("subject_id")
elig = subj[(subj.has_simon == 1) & subj.trials_simon.isin(["ok", "partial"]) & subj.moca.notna()]
p3 = set(pd.read_csv(REPO / "results" / "features" / "phase3_features.csv").subject_id)
res = Parallel(n_jobs=8)(delayed(subject_power)(s) for s in elig.index)
df = pd.DataFrame(res).set_index("subject_id").join(subj[["group", "age", "moca"]])
df["in_phase3"] = df.index.isin(p3)
df.to_csv(OUT / "cz_delta_theta.csv")
df = df[df.n_trials >= 20]
print(f"subjects with >= 20 kept trials: {len(df)} (PD {int((df.group == 'PD').sum())}); "
      f"trials median {df.n_trials.median():.0f}")

feats = [c for c in df.columns if c.endswith(("_db", "_log10abs"))]
rows = []
for sname, m in (("PD, all eligible", df.group == "PD"), ("PD, Phase 3 sample", (df.group == "PD") & df.in_phase3),
                 ("all, Phase 3 sample", df.in_phase3), ("Control, all eligible", df.group == "Control")):
    d = df[m]
    for c in feats:
        r, p = stats.spearmanr(d[c], d["moca"])
        rp, pp = partial_spearman(d[c].to_numpy(), d["moca"].to_numpy(), d["age"].to_numpy())
        rows.append({"sample": sname, "n": len(d), "feature": c, "rho_moca": r, "p": p,
                     "partial_rho_age": rp, "p_partial": pp})
tab = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(tab[tab.feature.str.contains("_db")].round(3).to_string(index=False))
print("\nabsolute log10 power (no baseline):")
print(tab[tab.feature.str.contains("log10abs")].round(3).to_string(index=False))

# Cognitive tiers as in the paper (PD: MoCA >= 26 / 22-25 / < 22) and controls; one-way ANOVA eta^2
pdd = df[df.group == "PD"].copy()
pdd["tier"] = pd.cut(pdd.moca, [-1, 21.5, 25.5, 31], labels=["PDD (<22)", "PD-MCI (22-25)", "PD (>=26)"])
print("\nPD cognitive tiers (paper's cut points), total power dB, mean (SD) and n:")
for c in ("total_delta_400-750ms_db", "total_theta_400-750ms_db", "total_delta_0-500ms_db"):
    g = pdd.groupby("tier")[c]
    ctrl = df.loc[df.group == "Control", c]
    groups = [v.to_numpy() for _, v in g] + [ctrl.to_numpy()]
    F, pF = stats.f_oneway(*groups)
    allv = np.concatenate(groups)
    eta2 = sum(len(v) * (v.mean() - allv.mean()) ** 2 for v in groups) / ((allv - allv.mean()) ** 2).sum()
    desc = ", ".join(f"{k} {v.mean():+.2f} ({v.std():.2f}) n={len(v)}" for k, v in g) + \
        f", Control {ctrl.mean():+.2f} ({ctrl.std():.2f}) n={len(ctrl)}"
    print(f"  {c}: {desc}; 4-group ANOVA F = {F:.2f}, p = {pF:.4f}, eta^2 = {eta2:.3f}")
