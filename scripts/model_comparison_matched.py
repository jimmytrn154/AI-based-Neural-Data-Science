"""Model comparison with matched inputs and a fair baseline test (Dec 9; exploratory).

Evaluation v2 everywhere (config.yaml -> evaluation_v2; src/evaluation.py for every metric):
  MoCA < 26        results/features/phase3_folds.csv            (135; baseline M0 = age, sex, group)
  PD vs control    results/features/phase3_folds_pd.csv         (135; baseline age + sex)
  Spectral (QC)    results/features/folds_spectral_qc_<t>.csv   (110; baseline refitted on the 110)
Every model: pooled out-of-fold AUC with a 2000-resample subject-bootstrap 95% CI, and the mean
within-fold AUC. Logistic models: repeat 1 and the 20-repeat mean (pooled AUC per repeat, then
averaged; CI from the same bootstrap). Deep models (EEGNet): repeat 1. Every delta AUC: paired
subject-level bootstrap (2000 resamples, random_seed; the same resamples for every model of one
target and sample). Spectral: pooled AUC on the re-stratified QC folds only (reporting rule).

Models (inputs matched; 62 channels for the deep models)
  Microstate LogReg  Rest: rest_cov_A..E | Simon: simon_cov_A..E + N2 delta C + theta delta E |
                     Rest + Simon: EEG_LogReg (Phase 3, 5 features)
  EEGNet (v2)        Rest 4-s windows | Simon cue epochs   (scripts/mc_eegnet.py, repeat 1)
  LaBraM probe       Rest (existing embeddings) | Simon cue epochs (scripts/mc_inputs.py);
                     StandardScaler -> PCA(20, whitened) -> L2 logistic, PCA inside training folds
  Spectral           Rest (P2.8 table, 4 features, median imputation inside folds), QC 110
  Cz delta (Singh 2023)  Simon: Cz total and evoked delta 1-4 Hz, 0.4-0.75 s, dB vs -0.3 to
                     -0.2 s (scripts/diagnostics/moca_positive_control.py)
All logistic fits as scripts/phase3_models.py: StandardScaler + L2 logistic (lbfgs), C from
10^-3..10^3 (13 values) by inner stratified 3-fold CV on ROC AUC, inside each training fold.

1. Direct comparison (descriptive): each EEG model minus the baseline, same subjects and folds.
2. Incremental (the fair test): baseline + EEG vs baseline.
   Logistic models refitted with the baseline covariates added (LaBraM: PCA of the embedding
   fitted in the training folds, then concatenated with the scaled covariates).
   EEGNet: stacking, i.e. L2 logistic (nested C as above) on the baseline covariates + EEGNet's
   out-of-fold logit, fitted within the same repeat-1 folds. FLAG: the stacker reuses out-of-fold
   outputs. A training subject's EEGNet logit comes from a network whose training set included
   the stacker's test fold, so the stacked estimate is mildly optimistic.

Writes results/exploratory/model_comparison_matched.csv (summary metrics, no labels).
Run from the repo root, after scripts/mc_inputs.py and scripts/mc_eegnet.py --input simon|rest:
  python scripts/model_comparison_matched.py
"""
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src import evaluation as ev
from src import io as pio

warnings.filterwarnings("ignore")
cfg = pio.load_config()
SEED = cfg["random_seed"]
C_GRID = np.logspace(-3, 3, 13)
N_PCA = 20
FEAT, EXPL = REPO / "results" / "features", REPO / "results" / "exploratory"
SPEC_FILE = REPO / "P2_8_Seonwoo" / "03_results" / "tables" / "p2_8_rest_spectral.csv"
CONF_FILE = REPO / "seonwoo_S1-S6_review" / "results" / "features" / "conflict.csv"
CZ_FILE = REPO / "results" / "diagnostics" / "cz_delta_theta.csv"

# ---- data --------------------------------------------------------------------------------------
feat = pd.read_csv(FEAT / "phase3_features.csv").set_index("subject_id")
ids = list(feat.index)
subj = pio.load_subjects(cfg).set_index("subject_id").loc[ids]
micro = pd.read_csv(FEAT / "microstates_task.csv").set_index("subject_id").loc[ids]
conf = pd.read_csv(CONF_FILE).set_index("subject_id").loc[ids]
spec = pd.read_csv(SPEC_FILE).set_index("subject_id").reindex(ids)
cz = pd.read_csv(CZ_FILE).set_index("subject_id").loc[ids]
zr = np.load(EXPL / "labram_embeddings.npz")
zs = np.load(EXPL / "labram_simon_embeddings.npz")
assert list(zr["subject_id"]) == ids and list(zs["subject_id"]) == ids

data = pd.DataFrame(index=pd.Index(ids, name="subject_id"))
data["age"] = subj["age"].astype(float)
data["sex"] = subj["gender"].map({"M": 1, "F": 0})
data["group"] = subj["group"].map({"PD": 1, "Control": 0})
for s in "ABCDE":
    data[f"rest_cov_{s}"] = micro[f"rest_cov_{s}"]
    data[f"simon_cov_{s}"] = micro[f"simon_cov_{s}"]
data["simon_minus_rest_cov_E"] = micro["simon_cov_E"] - micro["rest_cov_E"]
data["simon_conflict_n2_C"] = conf["simon_conflict_n2_C"]
data["simon_conflict_theta_E"] = conf["simon_conflict_theta_E"]
SPECTRAL = ["rest_alpha_peak_cf_hz", "rest_alpha_peak_height_log10", "rest_aperiodic_exponent",
            "rest_aperiodic_offset_log10"]
for c in SPECTRAL:
    data[c] = spec[c]
data["cz_total_delta_db"] = cz["total_delta_400-750ms_db"]
data["cz_evoked_delta_db"] = cz["evoked_delta_400-750ms_db"]
LAB_R = [f"lr{i}" for i in range(zr["embedding"].shape[1])]
LAB_S = [f"ls{i}" for i in range(zs["embedding"].shape[1])]
data = data.join(pd.DataFrame(zr["embedding"], index=ids, columns=LAB_R))
data = data.join(pd.DataFrame(zs["embedding"], index=ids, columns=LAB_S))
qc = spec["rest_analysis_qc_pass"].astype(bool)
QC_IDS = [s for s in ids if qc[s]]

Y = {"moca": feat["target"].astype(int), "diagnosis": data["group"].astype(int)}
BASE = {"moca": ["age", "sex", "group"], "diagnosis": ["age", "sex"]}
BASE_NAME = {"moca": "M0 (age, sex, group)", "diagnosis": "age + sex"}
FOLD_FILE = {("moca", "all"): "phase3_folds.csv", ("diagnosis", "all"): "phase3_folds_pd.csv",
             ("moca", "spectral_qc"): "folds_spectral_qc_moca.csv",
             ("diagnosis", "spectral_qc"): "folds_spectral_qc_diagnosis.csv"}
SAMPLE_IDS = {"all": ids, "spectral_qc": QC_IDS}

LOGISTIC = [  # (model, input, columns, PCA columns, sample, exploratory)
    ("Microstate LogReg", "Rest", [f"rest_cov_{s}" for s in "ABCDE"], None, "all", True),
    ("Microstate LogReg", "Simon", [f"simon_cov_{s}" for s in "ABCDE"]
     + ["simon_conflict_n2_C", "simon_conflict_theta_E"], None, "all", True),
    ("Microstate LogReg", "Rest + Simon", ["rest_cov_E", "rest_cov_B", "simon_minus_rest_cov_E",
                                           "simon_conflict_n2_C", "simon_conflict_theta_E"], None, "all", False),
    ("LaBraM", "Rest", [], LAB_R, "all", True),
    ("LaBraM", "Simon", [], LAB_S, "all", True),
    ("Spectral", "Rest", SPECTRAL, None, "spectral_qc", True),
    ("Cz delta (Singh 2023)", "Simon", ["cz_total_delta_db", "cz_evoked_delta_db"], None, "all", True),
]
DEEP = [("EEGNet", "Rest", "mc_eegnet_rest_oof.csv", True), ("EEGNet", "Simon", "mc_eegnet_simon_oof.csv", False)]


def make_model(cols, pca_cols, impute):
    clf = LogisticRegression(penalty="l2", solver="lbfgs", max_iter=10000)
    inner = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEED)
    if pca_cols:
        emb = Pipeline([("scale", StandardScaler()), ("pca", PCA(n_components=N_PCA, whiten=True, random_state=SEED))])
        if cols:
            pre = ColumnTransformer([("emb", emb, pca_cols), ("cov", StandardScaler(), cols)])
            pipe = Pipeline([("pre", pre), ("clf", clf)])
        else:                                              # identical to scripts/exploratory_foundation.py
            pipe = Pipeline([("scale", StandardScaler()), ("pca", emb.named_steps["pca"]), ("clf", clf)])
    else:
        steps = ([("impute", SimpleImputer(strategy="median"))] if impute else []) + [("scale", StandardScaler()), ("clf", clf)]
        pipe = Pipeline(steps)
    return GridSearchCV(pipe, {"clf__C": C_GRID}, scoring="roc_auc", cv=inner)


def run_cv(sample_ids, folds, X, y, cols, pca_cols=None, impute=False, repeats=None):
    """OOF (n_repeats, n) and fold ids, on the given fold file restricted to nothing (folds were
    made for exactly these subjects)."""
    assert set(folds.subject_id) == set(sample_ids)
    reps = sorted(folds.repeat.unique()) if repeats is None else repeats
    pos = {s: i for i, s in enumerate(sample_ids)}
    oof = np.full((len(reps), len(sample_ids)), np.nan)
    fid = np.zeros_like(oof, dtype=int)
    use = list(cols) + list(pca_cols or [])
    for ri, r in enumerate(reps):
        fr = folds[folds.repeat == r]
        for k in sorted(fr.fold.unique()):
            te = fr.loc[fr.fold == k, "subject_id"].to_numpy()
            tr = fr.loc[fr.fold != k, "subject_id"].to_numpy()
            m = make_model(cols, pca_cols, impute).fit(X.loc[tr, use], y.loc[tr])
            ii = [pos[s] for s in te]
            oof[ri, ii] = m.predict_proba(X.loc[te, use])[:, 1]
            fid[ri, ii] = k
    assert not np.isnan(oof).any()
    return oof, fid


rows = []


def add_row(target, sample, model, input_, analysis, folds_label, yv, oof, fid, exploratory,
            base_oof=None, note=""):
    est, lo, hi = ev.bootstrap_mean_auc(yv, oof, SEED)
    m = ev.evaluate(yv, oof, fid, SEED, n_boot=10)       # within-fold mean over repeat x fold
    assert abs(m["auc_pooled_mean"] - est) < 1e-9          # pooled: same quantity, CI from above
    r = {"target": target, "sample": sample, "n": len(yv), "n_pos": int(yv.sum()), "model": model,
         "input": input_, "analysis": analysis, "folds": folds_label, "exploratory": exploratory,
         "auc_pooled": est, "auc_pooled_ci_low": lo, "auc_pooled_ci_high": hi,
         "auc_within_fold_mean": m["auc_within_fold_mean"]}
    if base_oof is not None:
        d = ev.paired_delta(yv, oof, base_oof, SEED, fold_ids=fid)
        r.update({"delta_vs_baseline": d["delta"], "delta_ci_low": d["ci_low"], "delta_ci_high": d["ci_high"],
                  "delta_within_fold": d["delta_within_fold"]})
    r["note"] = note
    rows.append(r)
    tag = f"{model} [{input_}] {analysis} ({folds_label})"
    extra = (f"  delta {r['delta_vs_baseline']:+.3f} [{r['delta_ci_low']:+.3f}, {r['delta_ci_high']:+.3f}] "
             f"within-fold {r['delta_within_fold']:+.3f}") if base_oof is not None else ""
    print(f"{target:9s} {sample:11s} {tag:62s} AUC {est:.3f} [{lo:.3f}, {hi:.3f}]  within {r['auc_within_fold_mean']:.3f}{extra}",
          flush=True)


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def main():
    for t in ("moca", "diagnosis"):
        base_cache = {}
        for sample in ("all", "spectral_qc"):
            sid = SAMPLE_IDS[sample]
            folds = pd.read_csv(FEAT / FOLD_FILE[(t, sample)])
            y = Y[t].loc[sid]
            yv = y.to_numpy()
            b_oof, b_fid = run_cv(sid, folds, data, y, BASE[t])
            base_cache[sample] = (b_oof, b_fid)
            for fl, sl in (("repeat 1", slice(0, 1)), ("20-repeat mean", slice(None))):
                add_row(t, sample, BASE_NAME[t], "non-EEG", "baseline", fl, yv, b_oof[sl], b_fid[sl], False)
            for model, input_, cols, pca_cols, msample, expl in LOGISTIC:
                if msample != sample:
                    continue
                impute = model == "Spectral"
                oof, fid = run_cv(sid, folds, data, y, cols, pca_cols, impute)
                assert (fid == b_fid).all()
                inc, _ = run_cv(sid, folds, data, y, list(cols) + BASE[t], pca_cols, impute)
                for fl, sl in (("repeat 1", slice(0, 1)), ("20-repeat mean", slice(None))):
                    add_row(t, sample, model, input_, "EEG alone vs baseline", fl, yv, oof[sl], fid[sl], expl,
                            base_oof=b_oof[sl])
                    add_row(t, sample, model, input_, "baseline + EEG vs baseline", fl, yv, inc[sl], fid[sl], expl,
                            base_oof=b_oof[sl])
            if sample != "all":
                continue
            for model, input_, fn, expl in DEEP:
                e = pd.read_csv(EXPL / fn)
                e = e[e.target == t].set_index("subject_id").loc[sid]
                f1 = folds[folds.repeat == 1].set_index("subject_id").loc[sid, "fold"].to_numpy()
                assert (e["fold"].to_numpy() == f1).all(), f"{fn}: folds differ from {FOLD_FILE[(t, sample)]}"
                p = e["prob"].to_numpy()[None, :]
                add_row(t, sample, model, input_, "EEG alone vs baseline", "repeat 1", yv, p, f1[None, :], expl,
                        base_oof=b_oof[:1])
                Xs = data[BASE[t]].copy()
                Xs["eegnet_logit"] = logit(e["prob"].to_numpy())
                st, _ = run_cv(sid, folds, Xs, y, BASE[t] + ["eegnet_logit"], repeats=[1])
                add_row(t, sample, model, input_, "baseline + EEG vs baseline", "repeat 1", yv, st, f1[None, :], expl,
                        base_oof=b_oof[:1], note="stacking on EEGNet out-of-fold logit (reuses out-of-fold outputs; "
                                                 "mildly optimistic)")

    out = pd.DataFrame(rows)
    out.to_csv(EXPL / "model_comparison_matched.csv", index=False)
    print(f"\nwrote results/exploratory/model_comparison_matched.csv ({len(out)} rows)")


if __name__ == "__main__":   # importable (scripts/mc_paired_simon_rest.py) without running
    main()
