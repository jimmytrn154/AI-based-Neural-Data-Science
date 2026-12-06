"""Exploratory A (Dec 6, added after the main results): resting spectral baseline.

EEG-only logistic model on the committed P2.8 resting spectral table
(P2_8_Seonwoo/03_results/tables/p2_8_rest_spectral.csv, primary posterior-median fit):
  rest_alpha_peak_cf_hz         alpha peak frequency (Hz)
  rest_alpha_peak_height_log10  alpha peak power above the aperiodic fit (0 if no alpha peak)
  rest_aperiodic_exponent       aperiodic exponent
  rest_aperiodic_offset_log10   aperiodic offset
The table has no relative theta / alpha / beta power columns, so none are used.

Sample: the 135 Phase 3 subjects that pass P2.8 QC (rest_analysis_qc_pass). Subjects without
an alpha peak have no alpha peak frequency; it is imputed with the training-fold median inside
each fold (SimpleImputer before StandardScaler). Sensitivity: the same model without the
alpha peak frequency (3 features, no imputation).

Pipeline, folds and metrics as scripts/phase3_models.py / scripts/p4b_compare.py: StandardScaler
+ L2 logistic (lbfgs), C by inner stratified 3-fold CV on ROC AUC; the Phase 3 folds
(phase3_folds.csv) restricted to the sample; repeat 1 and all 20 repeats (repeat-averaged
probabilities, and mean AUC over repeats). AUC and Brier with 95% percentile CIs from 2000
subject bootstrap resamples (random_seed; the same resamples for every model of one target
and sample); delta AUC Spectral - EEG_LogReg with the paired bootstrap CI.

Targets: MoCA < 26 (primary) and PD vs control (positive control). Comparators, on the
same sample: EEG_LogReg (5 microstate / ERP EEG features), M0 (age, sex, group for MoCA;
age, sex for diagnosis, because group IS the diagnosis label), and EEGNet repeat 1 (its
committed out-of-fold probabilities, trained on all 135; evaluated on the subset).
Comparators are refitted here; no existing result file is changed.

Also: a 200-permutation label null for Spectral on repeat 1 (where chance sits for this
pipeline; it is below 0.5 when features carry no signal) and descriptive univariate AUCs.

Writes results/exploratory/spectral_baseline.csv (aggregate metrics only, no labels).
Run from the repo root:  python scripts/exploratory_spectral.py
"""
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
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
FEAT = REPO / "results" / "features"
OUT = REPO / "results" / "exploratory"
SPEC_FILE = REPO / "P2_8_Seonwoo" / "03_results" / "tables" / "p2_8_rest_spectral.csv"

SPECTRAL = ["rest_alpha_peak_cf_hz", "rest_alpha_peak_height_log10",
            "rest_aperiodic_exponent", "rest_aperiodic_offset_log10"]
SPECTRAL_NOAPF = SPECTRAL[1:]
EEG_LOGREG = ["rest_cov_E", "rest_cov_B", "simon_minus_rest_cov_E",
              "simon_conflict_n2_C", "simon_conflict_theta_E"]

feat = pd.read_csv(FEAT / "phase3_features.csv").set_index("subject_id")
ids_all = list(feat.index)
folds = pd.read_csv(FEAT / "phase3_folds.csv")
subj = pio.load_subjects(cfg).set_index("subject_id").loc[ids_all]
spec = pd.read_csv(SPEC_FILE).set_index("subject_id").reindex(ids_all)
assert spec.index.notna().all() and spec["rest_analysis_qc_pass"].notna().all(), "spectral rows missing"

data = feat.join(spec[SPECTRAL + ["rest_analysis_qc_pass", "rest_alpha_present"]])
data["age"] = subj["age"].astype(float)
data["sex"] = subj["gender"].map({"M": 1, "F": 0})
data["group"] = subj["group"].map({"PD": 1, "Control": 0})
assert data[["age", "sex", "group"] + EEG_LOGREG].notna().all().all()
y_all = {"moca": data["target"].astype(int), "diagnosis": data["group"].astype(int)}
M0 = {"moca": ["age", "sex", "group"], "diagnosis": ["age", "sex"]}

eegnet = pd.read_csv(FEAT / "p4b_eegnet_oof.csv")


def make_model(impute):
    steps = ([("impute", SimpleImputer(strategy="median"))] if impute else []) + [
        ("scale", StandardScaler()),
        ("clf", LogisticRegression(penalty="l2", solver="lbfgs", max_iter=10000))]
    inner = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEED)
    return GridSearchCV(Pipeline(steps), {"clf__C": C_GRID}, scoring="roc_auc", cv=inner)


def run_cv(ids, cols, target):
    """OOF probabilities (n_repeats, n_subjects) on the Phase 3 folds restricted to ids."""
    f = folds[folds.subject_id.isin(ids)]
    pos = {s: i for i, s in enumerate(ids)}
    impute = data.loc[ids, cols].isna().any().any()
    oof = np.full((f["repeat"].nunique(), len(ids)), np.nan)
    for (r, k), fr in f.groupby(["repeat", "fold"]):
        test = fr["subject_id"].to_numpy()
        train = f.loc[(f["repeat"] == r) & (f["fold"] != k), "subject_id"].to_numpy()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = make_model(impute).fit(data.loc[train, cols], target.loc[train])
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


qc_ids = list(data.index[data["rest_analysis_qc_pass"].astype(bool)])
samples = {"spectral_qc": qc_ids, "all": ids_all}
rows = []
for t in ("moca", "diagnosis"):
    for sname, ids in samples.items():
        yv = y_all[t].loc[ids].to_numpy()
        idx = boot_idx(yv)
        models = {"EEG_LogReg": EEG_LOGREG, "M0": M0[t]}
        if sname == "spectral_qc":
            models = {"Spectral": SPECTRAL, "Spectral_noAPF": SPECTRAL_NOAPF, **models}
        probs = {}
        for m, cols in models.items():
            oof = run_cv(ids, cols, y_all[t])
            probs[(m, "repeat 1")] = oof[0]
            probs[(m, "20 repeats, averaged probabilities")] = oof.mean(0)
            aucs = [roc_auc_score(yv, o) for o in oof]
            rows.append({"target": t, "sample": sname, "model": m, "folds": "20 repeats, mean over repeats",
                         "n": len(ids), "n_pos": int(yv.sum()), "n_features": len(cols),
                         "auc": np.mean(aucs), "auc_ci_low": np.percentile(aucs, 2.5),
                         "auc_ci_high": np.percentile(aucs, 97.5),
                         "brier": np.mean([brier_score_loss(yv, o) for o in oof]),
                         "note": "CI = 2.5-97.5% of the 20 repeat AUCs"})
        en = eegnet[eegnet.target == t].set_index("subject_id").loc[ids, "prob"].to_numpy()
        probs[("EEGNet", "repeat 1")] = en
        for (m, fl), p in probs.items():
            auc_b = [roc_auc_score(yv[i], p[i]) for i in idx]
            bri_b = [brier_score_loss(yv[i], p[i]) for i in idx]
            rows.append({"target": t, "sample": sname, "model": m, "folds": fl, "n": len(ids),
                         "n_pos": int(yv.sum()), "n_features": len(models.get(m, [])) or np.nan,
                         "auc": roc_auc_score(yv, p), "auc_ci_low": np.percentile(auc_b, 2.5),
                         "auc_ci_high": np.percentile(auc_b, 97.5),
                         "brier": brier_score_loss(yv, p), "brier_ci_low": np.percentile(bri_b, 2.5),
                         "brier_ci_high": np.percentile(bri_b, 97.5),
                         "note": ("EEGNet trained on all 135 (Phase 4b), evaluated on this subset"
                                  if m == "EEGNet" and sname != "all" else "")})
        if sname == "spectral_qc":
            for fl in ("repeat 1", "20 repeats, averaged probabilities"):
                a, b = probs[("Spectral", fl)], probs[("EEG_LogReg", fl)]
                d = [roc_auc_score(yv[i], a[i]) - roc_auc_score(yv[i], b[i]) for i in idx]
                rows.append({"target": t, "sample": sname, "model": "delta Spectral - EEG_LogReg",
                             "folds": fl, "n": len(ids), "n_pos": int(yv.sum()),
                             "auc": roc_auc_score(yv, a) - roc_auc_score(yv, b),
                             "auc_ci_low": np.percentile(d, 2.5), "auc_ci_high": np.percentile(d, 97.5)})

# ---- label-permutation null for Spectral, repeat 1 (same folds, labels shuffled within sample).
# Cross-validated AUC with uninformative features and unstable inner-CV C can fall below 0.5;
# the null shows where chance actually sits for this pipeline and sample.
N_PERM = 200
for t in ("moca", "diagnosis"):
    ids = qc_ids
    yser = y_all[t].loc[ids]
    rng = np.random.default_rng(SEED)
    f1 = folds[folds.subject_id.isin(ids) & (folds["repeat"] == 1)]

    def rep1(yy):
        p = pd.Series(np.nan, index=ids)
        for k, fr in f1.groupby("fold"):
            te, tr = fr.subject_id.to_numpy(), f1.loc[f1.fold != k, "subject_id"].to_numpy()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                m = make_model(True).fit(data.loc[tr, SPECTRAL], yy.loc[tr])
            p[te] = m.predict_proba(data.loc[te, SPECTRAL])[:, 1]
        return roc_auc_score(yy, p)

    obs = rep1(yser)
    null = np.array([rep1(pd.Series(rng.permutation(yser.to_numpy()), index=ids)) for _ in range(N_PERM)])
    rows.append({"target": t, "sample": "spectral_qc", "model": "Spectral: label-permutation null",
                 "folds": "repeat 1", "n": len(ids), "n_pos": int(yser.sum()),
                 "auc": null.mean(), "auc_ci_low": np.percentile(null, 2.5),
                 "auc_ci_high": np.percentile(null, 97.5),
                 "note": f"{N_PERM} label permutations; CI = 2.5-97.5% of null AUCs; observed {obs:.3f}, "
                         f"two-sided permutation p = {min(1, 2 * (min((null <= obs).sum(), (null >= obs).sum()) + 1) / (N_PERM + 1)):.3f}"
                         " ((k+1)/(N+1))"})
    for c in SPECTRAL:
        v = data.loc[ids, c]
        ok = v.notna()
        rows.append({"target": t, "sample": "spectral_qc", "model": f"univariate {c}", "folds": "none (in-sample)",
                     "n": int(ok.sum()), "n_pos": int(yser[ok].sum()), "n_features": 1,
                     "auc": roc_auc_score(yser[ok], v[ok]),
                     "note": "descriptive: raw feature value as score, no model"})

out = pd.DataFrame(rows)
OUT.mkdir(parents=True, exist_ok=True)
out.to_csv(OUT / "spectral_baseline.csv", index=False)

n_noalpha = int((data.loc[qc_ids, "rest_alpha_present"] == 0).sum())
print(f"Spectral columns used: {SPECTRAL}")
print(f"P2.8 QC: {len(qc_ids)} of {len(ids_all)} pass; {len(ids_all) - len(qc_ids)} excluded; "
      f"{n_noalpha} of the {len(qc_ids)} have no alpha peak (APF imputed in folds)")
pd.set_option("display.width", 220)
print(out.drop(columns=["note"]).round(3).to_string(index=False))
