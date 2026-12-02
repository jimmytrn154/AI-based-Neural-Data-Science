"""P3.2: Phase 3 nested models M0 -> M3 (config.yaml -> phase3, K5 only).

Reads results/features/phase3_features.csv and phase3_folds.csv (scripts/phase3_inputs.py);
group, age and sex are joined from subjects.csv in memory only.

Per fold of every repeat (the SAME folds for every model): Pipeline(StandardScaler,
LogisticRegression l2 / lbfgs) with C chosen by inner stratified 3-fold CV on the
training fold only (phase3.cv.c_grid, inner_scoring). Out-of-fold probabilities are
averaged per subject over the 20 repeats.

Writes
  results/features/phase3_model_comparison.csv  long format: analysis, sample, model, metric,
                                                value, ci_low, ci_high
  results/features/phase3_oof_predictions.csv   subject_id, sample, model, prob (repeat-
                                                averaged), prob_repeat1 (for EEGNet, Phase 4b)
  results/figures/chuong_phase3_auc.png

Primary (phase3.primary): delta AUC M3 - M2 on the repeat-averaged probabilities, 95% CI
from 2000 subject bootstrap resamples. M1 - M0 and M2 - M1 are descriptive. Within-PD
models (no group) on the same folds restricted to PD, descriptive only.

Run from the repo root:  python scripts/phase3_models.py
"""
import sys
import warnings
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
C_GRID = np.logspace(-3, 3, 13)      # phase3.cv.c_grid
INNER_SCORING = "roc_auc"            # phase3.cv.inner_scoring
N_BOOT = 2000                        # phase3.primary
FEAT = REPO / "results" / "features"

MODELS = {
    "M0": ["age", "sex", "group"],
    "M1": ["simon_err_inc", "simon_effect_rt"],
    "M2": ["rest_cov_E", "rest_cov_B"],
    "M3": ["simon_minus_rest_cov_E", "simon_conflict_n2_C", "simon_conflict_theta_E"],
}
cols, nested = [], {}
for name, add in MODELS.items():
    cols = cols + add
    nested[name] = list(cols)

# ---- data: features + demographics joined in memory only -----------------
feat = pd.read_csv(FEAT / "phase3_features.csv").set_index("subject_id")
folds = pd.read_csv(FEAT / "phase3_folds.csv")
subj = pio.load_subjects(cfg).set_index("subject_id").loc[feat.index]
data = feat.copy()
data["age"] = subj["age"].astype(float)
data["sex"] = subj["gender"].map({"M": 1, "F": 0})        # phase3.coding
data["group"] = subj["group"].map({"PD": 1, "Control": 0})
assert data[nested["M3"] + ["target"]].notna().all().all(), "missing values"
assert set(folds.subject_id) == set(data.index)


def make_model():
    pipe = Pipeline([("scale", StandardScaler()),
                     ("clf", LogisticRegression(penalty="l2", solver="lbfgs", max_iter=10000))])
    inner = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEED)
    return GridSearchCV(pipe, {"clf__C": C_GRID}, scoring=INNER_SCORING, cv=inner)


def run_cv(sample_ids, model_cols):
    """OOF probabilities, shape (n_repeats, n_subjects), and chosen C per fold."""
    d = data.loc[sample_ids]
    f = folds[folds.subject_id.isin(sample_ids)]
    reps = sorted(f["repeat"].unique())
    pos = {s: i for i, s in enumerate(sample_ids)}
    oof = np.full((len(reps), len(sample_ids)), np.nan)
    chosen = []
    for r in reps:
        fr = f[f["repeat"] == r]
        for k in sorted(fr["fold"].unique()):
            test = fr.loc[fr["fold"] == k, "subject_id"].to_numpy()
            train = fr.loc[fr["fold"] != k, "subject_id"].to_numpy()
            m = make_model().fit(d.loc[train, model_cols], d.loc[train, "target"])
            oof[r - 1, [pos[s] for s in test]] = m.predict_proba(d.loc[test, model_cols])[:, 1]
            chosen.append(m.best_params_["clf__C"])
    assert not np.isnan(oof).any()
    return oof, np.array(chosen)


def boot_delta(y, p_a, p_b, rng):
    """Percentile CI of AUC(p_a) - AUC(p_b) over subject bootstrap resamples."""
    n, out = len(y), []
    while len(out) < N_BOOT:
        i = rng.integers(0, n, n)
        if y[i].min() == y[i].max():
            continue                     # resample without both classes: redraw
        out.append(roc_auc_score(y[i], p_a[i]) - roc_auc_score(y[i], p_b[i]))
    return np.percentile(out, [2.5, 97.5])


rows, preds, oofs = [], [], {}
def add(analysis, sample, model, metric, value, lo=np.nan, hi=np.nan):
    rows.append({"analysis": analysis, "sample": sample, "model": model, "metric": metric,
                 "value": value, "ci_low": lo, "ci_high": hi})


samples = {"all": sorted(data.index), "PD": sorted(data.index[data["group"] == 1])}
for sname, ids in samples.items():
    y = data.loc[ids, "target"].to_numpy()
    add("sample", sname, "", "n", len(ids)); add("sample", sname, "", "n_impaired", int(y.sum()))
    for mname, mcols in nested.items():
        if sname == "PD":
            mcols = [c for c in mcols if c != "group"]     # within PD: same models without group
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            oof, chosen = run_cv(ids, mcols)
        oofs[(sname, mname)] = oof
        p_avg = oof.mean(axis=0)
        auc_r = np.array([roc_auc_score(y, o) for o in oof])
        brier_r = np.array([brier_score_loss(y, o) for o in oof])
        add("cv20", sname, mname, "n_features", len(mcols))
        add("cv20", sname, mname, "auc_repeat_averaged_prob", roc_auc_score(y, p_avg))
        add("cv20", sname, mname, "brier_repeat_averaged_prob", brier_score_loss(y, p_avg))
        add("cv20", sname, mname, "auc_mean_over_repeats", auc_r.mean(), auc_r.min(), auc_r.max())
        add("cv20", sname, mname, "auc_sd_over_repeats", auc_r.std(ddof=1))
        add("cv20", sname, mname, "brier_mean_over_repeats", brier_r.mean(), brier_r.min(), brier_r.max())
        add("cv20", sname, mname, "median_C", float(np.median(chosen)))
        add("repeat1", sname, mname, "auc", auc_r[0])
        add("repeat1", sname, mname, "brier", brier_r[0])
        preds.append(pd.DataFrame({"subject_id": ids, "sample": sname, "model": mname,
                                   "prob": p_avg, "prob_repeat1": oof[0]}))
        print(f"{sname:>3} {mname}: AUC(avg prob) {roc_auc_score(y, p_avg):.3f}  "
              f"mean AUC {auc_r.mean():.3f} ± {auc_r.std(ddof=1):.3f}  "
              f"Brier {brier_score_loss(y, p_avg):.3f}")

    rng = np.random.default_rng(SEED)
    for a, b, label in (("M3", "M2", "primary"), ("M1", "M0", "descriptive"), ("M2", "M1", "descriptive")):
        pa, pb = oofs[(sname, a)].mean(axis=0), oofs[(sname, b)].mean(axis=0)
        d = roc_auc_score(y, pa) - roc_auc_score(y, pb)
        lo, hi = boot_delta(y, pa, pb, rng)
        an = "delta_auc_primary" if (label == "primary" and sname == "all") else "delta_auc_descriptive"
        add(an, sname, f"{a}-{b}", "delta_auc_repeat_averaged_prob", d, lo, hi)
        print(f"{sname:>3} ΔAUC {a}-{b}: {d:+.3f} [{lo:+.3f}, {hi:+.3f}] ({an})")

# ---- M3 refit on all 135 (descriptive coefficients, standardized features) ----
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    full = make_model().fit(data[nested["M3"]], data["target"])
clf = full.best_estimator_.named_steps["clf"]
add("m3_refit_all", "all", "M3", "C", full.best_params_["clf__C"])
add("m3_refit_all", "all", "M3", "coef_intercept", float(clf.intercept_[0]))
for c, w in zip(nested["M3"], clf.coef_[0]):
    add("m3_refit_all", "all", "M3", f"coef_{c}", float(w))

# ---- EEG_LogReg (added Dec 2): the M3 EEG features without age, sex, group or behavior.
# Fair comparison for EEGNet (Phase 4b), which sees only EEG. Same pipeline and folds;
# full sample only; run after everything above so no earlier row or RNG stream changes.
EEG_LOGREG = ["rest_cov_E", "rest_cov_B", "simon_minus_rest_cov_E",
            "simon_conflict_n2_C", "simon_conflict_theta_E"]
ids = samples["all"]
y = data.loc[ids, "target"].to_numpy()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    oof, chosen = run_cv(ids, EEG_LOGREG)
p_avg = oof.mean(axis=0)
auc_r = np.array([roc_auc_score(y, o) for o in oof])
brier_r = np.array([brier_score_loss(y, o) for o in oof])
add("cv20", "all", "EEG_LogReg", "n_features", len(EEG_LOGREG))
add("cv20", "all", "EEG_LogReg", "auc_repeat_averaged_prob", roc_auc_score(y, p_avg))
add("cv20", "all", "EEG_LogReg", "brier_repeat_averaged_prob", brier_score_loss(y, p_avg))
add("cv20", "all", "EEG_LogReg", "auc_mean_over_repeats", auc_r.mean(), auc_r.min(), auc_r.max())
add("cv20", "all", "EEG_LogReg", "auc_sd_over_repeats", auc_r.std(ddof=1))
add("cv20", "all", "EEG_LogReg", "brier_mean_over_repeats", brier_r.mean(), brier_r.min(), brier_r.max())
add("cv20", "all", "EEG_LogReg", "median_C", float(np.median(chosen)))
add("repeat1", "all", "EEG_LogReg", "auc", auc_r[0])
add("repeat1", "all", "EEG_LogReg", "brier", brier_r[0])
preds.append(pd.DataFrame({"subject_id": ids, "sample": "all", "model": "EEG_LogReg",
                           "prob": p_avg, "prob_repeat1": oof[0]}))
print(f"all EEG_LogReg: AUC(avg prob) {roc_auc_score(y, p_avg):.3f}  mean AUC {auc_r.mean():.3f} "
      f"± {auc_r.std(ddof=1):.3f}  Brier {brier_score_loss(y, p_avg):.3f}  "
      f"repeat 1 AUC {auc_r[0]:.3f} Brier {brier_r[0]:.3f}  median C {np.median(chosen):g}")

out = pd.DataFrame(rows)
out.to_csv(FEAT / "phase3_model_comparison.csv", index=False)
pd.concat(preds).to_csv(FEAT / "phase3_oof_predictions.csv", index=False)

# ---- figure ------------------------------------------------------------------
BLUE, ORANGE = "#257de0", "#f47230"      # dataviz reference palette, slots 1-2 (validated)
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={"width_ratios": [1.6, 1]})
ax = axes[0]
cv = out[(out.analysis == "cv20") & (out["sample"] == "all")].set_index(["model", "metric"])["value"]
x = np.arange(4)
names = list(nested)
mean = [cv[(m, "auc_mean_over_repeats")] for m in names]
sd = [cv[(m, "auc_sd_over_repeats")] for m in names]
avg = [cv[(m, "auc_repeat_averaged_prob")] for m in names]
ax.errorbar(x - 0.09, mean, yerr=sd, fmt="o", ms=8, color=BLUE, lw=2, capsize=0,
            label="Mean AUC over 20 repeats (± SD)")
ax.plot(x + 0.09, avg, "D", ms=8, color=ORANGE, mec="white", mew=2,
        label="AUC of repeat-averaged probability")
for xi, v in zip(x, avg):
    ax.annotate(f"{v:.2f}", (xi + 0.09, v), xytext=(10, 0), textcoords="offset points",
                va="center", fontsize=9, color=INK)
ax.axhline(0.5, color=INK2, lw=1, ls="--")
ax.text(3.45, 0.505, "chance", color=INK2, fontsize=8, ha="right", va="bottom")
ax.set_xticks(x, ["M0\nage, sex, group", "M1\n+ behavior", "M2\n+ Rest E, B", "M3\n+ Simon − Rest,\nconflict"],
              fontsize=9, color=INK)
ax.set_ylabel("Cross-validated AUC", color=INK)
ax.set_ylim(0.4, 1.0); ax.set_xlim(-0.5, 3.5)
ax.set_title("MoCA < 26: nested models (N = 135, 57 impaired)", fontsize=11, color=INK, loc="left")
ax.legend(frameon=False, fontsize=8.5, loc="upper left")

ax = axes[1]
dl = out[out.metric == "delta_auc_repeat_averaged_prob"].query("sample == 'all'").set_index("model")
order = ["M1-M0", "M2-M1", "M3-M2"]
yy = np.arange(3)[::-1]
for yi, m in zip(yy, order):
    r = dl.loc[m]
    col = BLUE if m == "M3-M2" else INK2
    ax.plot([r.ci_low, r.ci_high], [yi, yi], color=col, lw=2, solid_capstyle="round")
    ax.plot(r.value, yi, "o", ms=8, color=col, mec="white", mew=2)
    ax.annotate(f"{r.value:+.3f} [{r.ci_low:+.3f}, {r.ci_high:+.3f}]", (r.ci_high, yi),
                xytext=(6, 0), textcoords="offset points", va="center", fontsize=8.5, color=INK)
ax.axvline(0, color=INK2, lw=1)
ax.set_yticks(yy, ["M1 − M0", "M2 − M1", "M3 − M2\n(primary)"], fontsize=9, color=INK)
ax.set_xlabel("ΔAUC, 95% bootstrap CI", color=INK)
ax.set_title("Added value of each step", fontsize=11, color=INK, loc="left")
lo = min(dl.ci_low.min(), -0.05); hi = dl.ci_high.max()
ax.set_xlim(lo - 0.02, hi + 0.16)
for a in axes:
    a.grid(axis="y" if a is axes[0] else "x", color=GRID, lw=0.8); a.set_axisbelow(True)
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        a.spines[s].set_color(GRID)
    a.tick_params(colors=INK2)
fig.tight_layout()
fig.savefig(REPO / "results" / "figures" / "chuong_phase3_auc.png", dpi=200)

print("\nM3 refit on all 135 (standardized coefficients, C = %g):" % full.best_params_["clf__C"])
for c, w in zip(nested["M3"], clf.coef_[0]):
    print(f"  {c:<26} {w:+.3f}")
