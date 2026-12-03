"""P4b: EEGNet vs logistic models on repeat 1 (config.yaml -> phase4.eegnet.comparison).

MoCA < 26   EEGNet (p4b_eegnet_oof.csv) next to EEG_LogReg and M0-M3 read from Phase 3
            (phase3_oof_predictions.csv, prob_repeat1; not refitted).
PD vs ctrl  EEGNet next to EEG_LogReg refitted with target = diagnosis (PD = 1): same 5 features,
            same pipeline as scripts/phase3_models.py (StandardScaler + L2 logistic, C by inner
            stratified 3-fold CV on ROC AUC), on the repeat-1 folds and on all 20 repeats.
            M0-M3 are not baselines here (they contain group).
Metrics     subject-level AUC and Brier with 95% percentile CIs from 2000 subject bootstrap
            resamples (random_seed; the same resamples for every model of a target, resamples
            with one class redrawn); delta AUC EEGNet - EEG_LogReg with the paired bootstrap CI.

Writes
  results/features/p4b_eegnet_vs_logistic.csv
  results/features/p4b_logistic_diagnosis_oof.csv   subject_id, target, prob_repeat1,
                                                    prob_cv20 (repeat-averaged); no labels
  results/private/p4b_logistic_diagnosis_oof_labelled.csv   the same plus label (git-ignored)
Labels are built here from phase3_features.csv (MoCA target) and subjects.csv (diagnosis); the
committed out-of-fold files carry none. If the local labelled EEGNet file exists, its labels
are checked against these.
  results/figures/chuong_p4b_eegnet.png
Run from the repo root (after scripts/p4b_eegnet.py):  python scripts/p4b_compare.py
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src import io as pio

cfg = pio.load_config()
SEED = cfg["random_seed"]
N_BOOT = 2000
C_GRID = np.logspace(-3, 3, 13)                       # phase3.cv.c_grid
EEG_LOGREG = ["rest_cov_E", "rest_cov_B", "simon_minus_rest_cov_E",
            "simon_conflict_n2_C", "simon_conflict_theta_E"]
FEAT, TABLES = REPO / "results" / "features", REPO / "results" / "tables"

feat = pd.read_csv(FEAT / "phase3_features.csv").set_index("subject_id")
ids = list(feat.index)
folds = pd.read_csv(FEAT / "phase3_folds.csv")
group = pio.load_subjects(cfg).set_index("subject_id").loc[ids, "group"].map({"PD": 1, "Control": 0})
y = {"moca": feat["target"].astype(int), "diagnosis": group.astype(int)}
eeg = pd.read_csv(FEAT / "p4b_eegnet_oof.csv")
assert "label" not in eeg.columns
PRIV = REPO / "results" / "private"
if (PRIV / "p4b_eegnet_oof_labelled.csv").exists():   # local copy: labels must agree
    lab = pd.read_csv(PRIV / "p4b_eegnet_oof_labelled.csv")
    for t, g in lab.groupby("target"):
        assert (g.set_index("subject_id")["label"] == y[t].loc[g.subject_id]).all(), t
    print("local labelled EEGNet file agrees with subjects.csv / phase3_features.csv labels")
p3 = pd.read_csv(FEAT / "phase3_oof_predictions.csv")
p3 = p3[p3["sample"] == "all"]


def make_model():                                     # as scripts/phase3_models.py
    pipe = Pipeline([("scale", StandardScaler()),
                     ("clf", LogisticRegression(penalty="l2", solver="lbfgs", max_iter=10000))])
    inner = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEED)
    return GridSearchCV(pipe, {"clf__C": C_GRID}, scoring="roc_auc", cv=inner)


def run_cv(cols, target):
    """OOF probabilities (n_repeats, n_subjects) for ``target`` on the Phase 3 folds."""
    pos = {s: i for i, s in enumerate(ids)}
    oof = np.full((folds["repeat"].nunique(), len(ids)), np.nan)
    for (r, k), fr in folds.groupby(["repeat", "fold"]):
        test = fr["subject_id"].to_numpy()
        train = folds.loc[(folds["repeat"] == r) & (folds["fold"] != k), "subject_id"].to_numpy()
        m = make_model().fit(feat.loc[train, cols], target.loc[train])
        oof[r - 1, [pos[s] for s in test]] = m.predict_proba(feat.loc[test, cols])[:, 1]
    assert not np.isnan(oof).any()
    return oof


def boot_idx(yv):
    rng, out = np.random.default_rng(SEED), []
    while len(out) < N_BOOT:
        i = rng.integers(0, len(yv), len(yv))
        if yv[i].min() != yv[i].max():
            out.append(i)
    return out


probs = {"moca": {}, "diagnosis": {}}
for t in probs:
    probs[t]["EEGNet"] = eeg[eeg.target == t].set_index("subject_id").loc[ids, "prob"].to_numpy()
for m in ["EEG_LogReg", "M0", "M1", "M2", "M3"]:
    probs["moca"][m] = p3[p3.model == m].set_index("subject_id").loc[ids, "prob_repeat1"].to_numpy()

oof_diag = run_cv(EEG_LOGREG, y["diagnosis"])
probs["diagnosis"]["EEG_LogReg"] = oof_diag[0]                    # repeat 1
probs["diagnosis"]["EEG_LogReg (20-repeat avg)"] = oof_diag.mean(0)
diag_oof = pd.DataFrame({"subject_id": ids, "target": "diagnosis", "label": y["diagnosis"].to_numpy(),
                         "prob_repeat1": oof_diag[0], "prob_cv20": oof_diag.mean(0)})
PRIV.mkdir(parents=True, exist_ok=True)
diag_oof.to_csv(PRIV / "p4b_logistic_diagnosis_oof_labelled.csv", index=False)   # git-ignored
diag_oof.drop(columns="label").to_csv(FEAT / "p4b_logistic_diagnosis_oof.csv", index=False)

rows = []
for t, models in probs.items():
    yv = y[t].to_numpy()
    idx = boot_idx(yv)
    for m, p in models.items():
        auc_b = [roc_auc_score(yv[i], p[i]) for i in idx]
        bri_b = [brier_score_loss(yv[i], p[i]) for i in idx]
        rows.append({"target": t, "model": m,
                     "folds": "repeat 1" if "avg" not in m else "20 repeats, averaged probabilities",
                     "refit_here": (t == "diagnosis" and m != "EEGNet"),
                     "n": len(yv), "n_pos": int(yv.sum()),
                     "auc": roc_auc_score(yv, p), "auc_ci_low": np.percentile(auc_b, 2.5),
                     "auc_ci_high": np.percentile(auc_b, 97.5),
                     "brier": brier_score_loss(yv, p), "brier_ci_low": np.percentile(bri_b, 2.5),
                     "brier_ci_high": np.percentile(bri_b, 97.5)})
    a, b = models["EEGNet"], models["EEG_LogReg"]
    d = [roc_auc_score(yv[i], a[i]) - roc_auc_score(yv[i], b[i]) for i in idx]
    rows.append({"target": t, "model": "delta EEGNet - EEG_LogReg", "folds": "repeat 1",
                 "refit_here": False, "n": len(yv), "n_pos": int(yv.sum()),
                 "auc": roc_auc_score(yv, a) - roc_auc_score(yv, b),
                 "auc_ci_low": np.percentile(d, 2.5), "auc_ci_high": np.percentile(d, 97.5)})
    if t == "diagnosis":
        aucs = [roc_auc_score(yv, r) for r in oof_diag]
        rows.append({"target": t, "model": "EEG_LogReg (20-repeat mean AUC)", "folds": "20 repeats",
                     "refit_here": True, "n": len(yv), "n_pos": int(yv.sum()),
                     "auc": float(np.mean(aucs)), "auc_ci_low": float(np.percentile(aucs, 2.5)),
                     "auc_ci_high": float(np.percentile(aucs, 97.5)), "note": "CI = 2.5-97.5% of the 20 repeat AUCs",
                     "brier": float(np.mean([brier_score_loss(yv, r) for r in oof_diag]))})
out = pd.DataFrame(rows)
out.to_csv(FEAT / "p4b_eegnet_vs_logistic.csv", index=False)
pd.set_option("display.width", 200)
print(out.drop(columns=["refit_here"]).round(3).to_string(index=False))

# ---- figure -------------------------------------------------------------------
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
fig = plt.figure(figsize=(13.5, 4.6))
gs = fig.add_gridspec(1, 3, width_ratios=[1.35, 0.9, 1.1])
axes = [fig.add_subplot(gs[i]) for i in range(3)]
panels = {"moca": "MoCA < 26 (repeat 1)", "diagnosis": "PD vs control (repeat 1)"}
for ax, (t, title) in zip(axes, panels.items()):
    d = out[(out.target == t) & out.model.isin(probs[t].keys())].reset_index(drop=True)
    yy = np.arange(len(d))[::-1]
    for yi, r in zip(yy, d.itertuples()):
        c = BLUE if r.model == "EEGNet" else (ORANGE if r.model.startswith("EEG_LogReg") else INK2)
        ax.plot([r.auc_ci_low, r.auc_ci_high], [yi, yi], color=c, lw=2, solid_capstyle="round")
        ax.scatter(r.auc, yi, s=55, color=c, edgecolor="white", linewidth=1.5, zorder=3)
        ax.text(r.auc_ci_high + 0.015, yi, f"{r.auc:.2f}", va="center", fontsize=8.5, color=INK)
    ax.axvline(0.5, color=INK2, lw=1, ls=":")
    ax.set_yticks(yy, d.model.str.replace(" (20-repeat avg)", "\n(20-repeat avg)"), color=INK, fontsize=9)
    ax.set_xlim(0.2, 1.05)
    ax.set_xlabel("Subject-level AUC (95% bootstrap CI)", color=INK)
    dl = out[(out.target == t) & (out.model == "delta EEGNet - EEG_LogReg")].iloc[0]
    ax.set_title(f"{title}\nΔAUC EEGNet − EEG_LogReg {dl.auc:+.2f} [{dl.auc_ci_low:+.2f}, {dl.auc_ci_high:+.2f}]",
                 fontsize=10, color=INK, loc="left")
ax = axes[2]
cur = pd.read_csv(TABLES / "p4b_training_curves.csv")
for t, c in (("moca", BLUE), ("diagnosis", AQUA)):
    for f, g in cur[cur.target == t].groupby("fold"):
        ax.plot(g.epoch, g.val_loss, color=c, lw=1.4, alpha=0.9,
                label=f"{'MoCA' if t == 'moca' else 'PD vs control'}: validation" if f == 1 else None)
        ax.plot(g.epoch, g.train_loss, color=c, lw=1, ls="--", alpha=0.6,
                label=f"{'MoCA' if t == 'moca' else 'PD vs control'}: training" if f == 1 else None)
ax.set_xlabel("Epoch", color=INK)
ax.set_ylabel("Weighted cross-entropy (trial level)", color=INK)
ax.set_title("EEGNet training curves (one line per fold)", fontsize=10, color=INK, loc="left")
ax.legend(frameon=False, fontsize=8)
for a in axes:
    a.grid(axis="x" if a is not ax else "y", color=GRID, lw=0.8); a.set_axisbelow(True)
    for sp in ("top", "right"):
        a.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        a.spines[sp].set_color(GRID)
    a.tick_params(colors=INK2)
fig.text(0.01, 0.005, "Blue: EEGNet; orange: EEG_LogReg (logistic regression, 5 EEG features); grey: Phase 3 M0-M3 "
         "(not refitted). N = 135. Values in results/features/p4b_eegnet_vs_logistic.csv.",
         fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(REPO / "results" / "figures" / "chuong_p4b_eegnet.png", dpi=200)
