"""Diagnostics (Dec 9): why do the EEG models fail on MoCA < 26 while they detect PD?

Read-only with respect to committed results: nothing under results/features, results/tables or
results/exploratory is written. Models are refitted in memory only, with the same pipelines and
folds as the committed scripts, to obtain per-subject out-of-fold probabilities that were not
saved (Spectral, LaBraM) and to scan the C grid. Output: stdout and results/diagnostics/
(git-ignored, local only).

Sections
  1  labels, joins, folds, orientation
  2  EEG_LogReg: AUC across the whole C grid (fixed C, inside the Phase 3 folds) + nested choice
  3  Spectral: below-chance AUC (pooled vs within-fold AUC, intercept-only model, permutation null)
  4  univariate scan (microstate K5 + conflict, spectral, LaBraM PCA; behavior as non-EEG reference)
  5  diagnosis confound: saved / refitted out-of-fold probabilities scored within PD and controls
  6  MoCA distribution near the cutoff

Run from the repo root:  python scripts/diagnostics/moca_tabular.py
"""
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src import io as pio

warnings.filterwarnings("ignore")
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 40)
cfg = pio.load_config()
SEED = cfg["random_seed"]
C_GRID = np.logspace(-3, 3, 13)
FEAT = REPO / "results" / "features"
OUT = REPO / "results" / "diagnostics"
OUT.mkdir(parents=True, exist_ok=True)
SPEC_FILE = REPO / "P2_8_Seonwoo" / "03_results" / "tables" / "p2_8_rest_spectral.csv"
CONF_FILE = REPO / "seonwoo_S1-S6_review" / "results" / "features" / "conflict.csv"
EEG_LOGREG = ["rest_cov_E", "rest_cov_B", "simon_minus_rest_cov_E",
              "simon_conflict_n2_C", "simon_conflict_theta_E"]
SPECTRAL = ["rest_alpha_peak_cf_hz", "rest_alpha_peak_height_log10",
            "rest_aperiodic_exponent", "rest_aperiodic_offset_log10"]


def hdr(t):
    print("\n" + "=" * 100 + f"\n{t}\n" + "=" * 100)


# ---- data ----------------------------------------------------------------------------------
subj_all = pio.load_subjects(cfg).set_index("subject_id")
feat = pd.read_csv(FEAT / "phase3_features.csv").set_index("subject_id")
ids = list(feat.index)
subj = subj_all.loc[ids]
folds = pd.read_csv(FEAT / "phase3_folds.csv")
data = feat.copy()
data["age"] = subj["age"].astype(float)
data["sex"] = subj["gender"].map({"M": 1, "F": 0})
data["group"] = subj["group"].map({"PD": 1, "Control": 0})
data["moca"] = subj["moca"].astype(float)
spec = pd.read_csv(SPEC_FILE).set_index("subject_id").reindex(ids)
data = data.join(spec[SPECTRAL + ["rest_analysis_qc_pass"]])
y_moca, y_diag = data["target"].astype(int), data["group"].astype(int)
is_pd = data["group"] == 1

# =============================================================================================
hdr("1. Labels, joins, folds, orientation")
chk = {}
chk["subjects.csv has no education column (correction cannot be checked)"] = not any(
    "edu" in c.lower() for c in subj_all.columns)
chk["MoCA integer-valued (no +1 correction visible)"] = bool((subj_all["moca"].dropna() % 1 == 0).all())
chk["target == (subjects.csv moca < 26) for all 135"] = bool((data["target"] == (data["moca"] < 26)).all())
chk["57 impaired / 78 not"] = (int(y_moca.sum()), int((1 - y_moca).sum())) == (57, 78)
chk["subject_id format sub-[PC]NNN, unique"] = bool(pd.Index(ids).str.match(r"^sub-[PC]\d{3}$").all()
                                                  and pd.Index(ids).is_unique)
chk["ID prefix agrees with group (P = PD, C = Control)"] = bool(
    (pd.Index(ids).str[4].map({"P": "PD", "C": "Control"}) == subj["group"].values).all())
chk["folds: 20 repeats x 135, each subject once per repeat"] = bool(
    folds.groupby("repeat").subject_id.nunique().eq(135).all()
    and folds.groupby(["repeat", "subject_id"]).size().eq(1).all() and folds.repeat.nunique() == 20)
fp = folds.merge(y_moca.rename("y"), left_on="subject_id", right_index=True).groupby(["repeat", "fold"]).y
chk["every test fold: 27 subjects, 11-12 impaired"] = bool(fp.size().eq(27).all() and fp.sum().between(11, 12).all())
e = pd.read_csv(FEAT / "p4b_eegnet_oof.csv")
r1 = folds[folds.repeat == 1].set_index("subject_id")["fold"]
for t in ("moca", "diagnosis"):
    g = e[e.target == t].set_index("subject_id")
    chk[f"EEGNet {t}: same 135 ids, fold == repeat-1 fold"] = bool(set(g.index) == set(ids)
                                                                   and (g["fold"] == r1.loc[g.index]).all())
priv = REPO / "results" / "private" / "p4b_eegnet_oof_labelled.csv"
if priv.exists():
    lab = pd.read_csv(priv)
    for t, yy in (("moca", y_moca), ("diagnosis", y_diag)):
        g = lab[lab.target == t].set_index("subject_id")
        chk[f"EEGNet private labels ({t}) == rebuilt labels"] = bool((g["label"] == yy.loc[g.index]).all())
emb_file = REPO / "results" / "exploratory" / "labram_embeddings.npz"
z = np.load(emb_file, allow_pickle=False)
chk["LaBraM embeddings: subject order == phase3_features order"] = list(z["subject_id"]) == ids
chk["spectral table: every Phase 3 subject has a row"] = bool(spec["rest_analysis_qc_pass"].notna().all())
for k, v in chk.items():
    print(f"{'PASS' if v else 'NOTE'}  {k}")

print("\nOrientation: AUC of the saved probability vs AUC of 1 - probability")
p3 = pd.read_csv(FEAT / "phase3_oof_predictions.csv")
orient = []
for (s_, m_), g in p3.groupby(["sample", "model"]):
    g = g.set_index("subject_id")
    orient.append({"file": "phase3_oof_predictions", "sample": s_, "model": m_, "target": "moca",
                   "auc_prob": roc_auc_score(y_moca.loc[g.index], g["prob"]),
                   "auc_1_minus_prob": roc_auc_score(y_moca.loc[g.index], 1 - g["prob"])})
for t, yy in (("moca", y_moca), ("diagnosis", y_diag)):
    g = e[e.target == t].set_index("subject_id")
    orient.append({"file": "p4b_eegnet_oof", "sample": "all", "model": "EEGNet", "target": t,
                   "auc_prob": roc_auc_score(yy.loc[g.index], g["prob"]),
                   "auc_1_minus_prob": roc_auc_score(yy.loc[g.index], 1 - g["prob"]),
                   "mean_prob_class0": g["prob"][yy.loc[g.index] == 0].mean(),
                   "mean_prob_class1": g["prob"][yy.loc[g.index] == 1].mean()})
print(pd.DataFrame(orient).round(3).to_string(index=False))


# ---- shared model code (identical to the committed scripts) ---------------------------------
def make_model(impute=False, pca=0, fixed_c=None):
    steps = ([("impute", SimpleImputer(strategy="median"))] if impute else []) + [("scale", StandardScaler())]
    if pca:
        steps += [("pca", PCA(n_components=pca, whiten=True, random_state=SEED))]
    steps += [("clf", LogisticRegression(penalty="l2", solver="lbfgs", max_iter=10000,
                                         C=fixed_c if fixed_c is not None else 1.0))]
    if fixed_c is not None:
        return Pipeline(steps)
    inner = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEED)
    return GridSearchCV(Pipeline(steps), {"clf__C": C_GRID}, scoring="roc_auc", cv=inner)


def run_cv(sample, X, y, impute=False, pca=0, fixed_c=None, repeats=None):
    """Phase 3 folds restricted to ``sample``; returns oof (n_rep, n), fold id (n_rep, n), chosen C."""
    f = folds[folds.subject_id.isin(sample)]
    if repeats is not None:
        f = f[f.repeat.isin(repeats)]
    reps = sorted(f.repeat.unique())
    pos = {s: i for i, s in enumerate(sample)}
    oof = np.full((len(reps), len(sample)), np.nan)
    fid = np.zeros_like(oof, dtype=int)
    chosen = []
    for ri, r in enumerate(reps):
        fr = f[f.repeat == r]
        for k in sorted(fr.fold.unique()):
            te = fr.loc[fr.fold == k, "subject_id"].to_numpy()
            tr = fr.loc[fr.fold != k, "subject_id"].to_numpy()
            m = make_model(impute, pca, fixed_c).fit(X.loc[tr], y.loc[tr])
            ii = [pos[s] for s in te]
            oof[ri, ii] = m.predict_proba(X.loc[te])[:, 1]
            fid[ri, ii] = k
            if fixed_c is None:
                chosen.append(m.best_params_["clf__C"])
    return oof, fid, np.array(chosen)


def within_fold_auc(yv, oof, fid):
    """Mean over (repeat, fold) of the AUC computed inside each test fold (no pooling)."""
    out = []
    for r in range(oof.shape[0]):
        for k in np.unique(fid[r]):
            m = fid[r] == k
            if 0 < yv[m].sum() < m.sum():
                out.append(roc_auc_score(yv[m], oof[r, m]))
    return float(np.mean(out))


def summarise(yv, oof, fid):
    return {"auc_rep1_pooled": roc_auc_score(yv, oof[0]),
            "auc_mean_over_repeats_pooled": np.mean([roc_auc_score(yv, o) for o in oof]),
            "auc_repeat_averaged_prob": roc_auc_score(yv, oof.mean(0)),
            "auc_within_fold_mean": within_fold_auc(yv, oof, fid)}


# =============================================================================================
hdr("2. EEG_LogReg (microstate / conflict): AUC across the C grid, fixed C inside the Phase 3 folds")
rows = []
for t, yy in (("moca", y_moca), ("diagnosis", y_diag)):
    yv = yy.loc[ids].to_numpy()
    for c in C_GRID:
        oof, fid, _ = run_cv(ids, data[EEG_LOGREG], yy, fixed_c=c)
        rows.append({"target": t, "C": c, **summarise(yv, oof, fid)})
    oof, fid, chosen = run_cv(ids, data[EEG_LOGREG], yy)
    rows.append({"target": t, "C": "nested (as committed)", **summarise(yv, oof, fid)})
    vc = pd.Series(chosen).value_counts().sort_index()
    print(f"{t}: nested-CV chosen C over 100 outer folds: " + ", ".join(f"{k:g}: {v}" for k, v in vc.items()))
cgrid = pd.DataFrame(rows)
print(cgrid.round(3).to_string(index=False))
cgrid.to_csv(OUT / "c_grid_eeg_logreg.csv", index=False)

# =============================================================================================
hdr("3. Spectral baseline: below-chance AUC")
qc = list(data.index[data["rest_analysis_qc_pass"].astype(bool)])
ys = y_moca.loc[qc]
yv = ys.to_numpy()
fq = folds[folds.subject_id.isin(qc)].merge(ys.rename("y"), left_on="subject_id", right_index=True)
prev = fq.groupby(["repeat", "fold"]).y.agg(["size", "sum"])
print(f"QC sample n = {len(qc)}, impaired = {int(yv.sum())}; folds restricted from the 135-stratified folds:")
print(f"  test-fold size {prev['size'].min()}-{prev['size'].max()}, impaired {prev['sum'].min()}-{prev['sum'].max()}, "
      f"impaired fraction {(prev['sum'] / prev['size']).min():.2f}-{(prev['sum'] / prev['size']).max():.2f}")
spec_oof, spec_fid, spec_c = run_cv(qc, data[SPECTRAL], ys, impute=True)
print("nested chosen C (100 outer folds): " + ", ".join(f"{k:g}: {v}" for k, v in pd.Series(spec_c).value_counts().sort_index().items()))
res = {"Spectral (nested C, as committed)": summarise(yv, spec_oof, spec_fid)}
# intercept-only: a model whose prediction is the training-fold prevalence (what C -> 0 converges to)
const = np.zeros_like(spec_oof)
for r in range(spec_oof.shape[0]):
    for k in np.unique(spec_fid[r]):
        m = spec_fid[r] == k
        const[r, m] = yv[~m].mean() + 1e-9 * np.random.default_rng(r * 10 + k).standard_normal(m.sum())
res["Intercept-only (training prevalence)"] = summarise(yv, const, spec_fid)
for c in (1e-3, 1.0, 1e3):
    o, f_, _ = run_cv(qc, data[SPECTRAL], ys, impute=True, fixed_c=c)
    res[f"Spectral fixed C = {c:g}"] = summarise(yv, o, f_)
spec_tab = pd.DataFrame(res).T
print(spec_tab.round(3).to_string())
# corr between per-fold test prevalence and per-fold mean prediction
pf = pd.DataFrame({"r": np.repeat(np.arange(20), len(qc)), "k": spec_fid.ravel(), "p": spec_oof.ravel(),
                   "y": np.tile(yv, 20)}).groupby(["r", "k"]).agg(p=("p", "mean"), y=("y", "mean"))
print(f"corr(per-fold test prevalence, per-fold mean predicted prob), 100 folds: {pf.corr().iloc[0, 1]:+.2f}")
# label-permutation null (repeat 1), pooled and within-fold AUC
rng = np.random.default_rng(SEED)
nulls = []
for i in range(200):
    yp = pd.Series(rng.permutation(yv), index=qc)
    o, f_, _ = run_cv(qc, data[SPECTRAL], yp, impute=True, repeats=[1])
    nulls.append((roc_auc_score(yp, o[0]), within_fold_auc(yp.to_numpy(), o, f_)))
nulls = np.array(nulls)
obs = (roc_auc_score(yv, spec_oof[0]), within_fold_auc(yv, spec_oof[:1], spec_fid[:1]))
for j, name in enumerate(("pooled repeat-1 AUC", "within-fold mean AUC, repeat 1")):
    nl = nulls[:, j]
    p = min(1, 2 * (min((nl <= obs[j]).sum(), (nl >= obs[j]).sum()) + 1) / (len(nl) + 1))
    print(f"  {name}: observed {obs[j]:.3f}; null mean {nl.mean():.3f}, 2.5-97.5% [{np.percentile(nl, 2.5):.3f}, "
          f"{np.percentile(nl, 97.5):.3f}]; two-sided p = {p:.3f}")
spec_tab.to_csv(OUT / "spectral_auc_diagnostics.csv")

# =============================================================================================
hdr("4. Univariate scan: Spearman with MoCA and AUC for MoCA < 26 (all; PD only, age-adjusted)")


def partial_spearman(x, yv_, cov):
    rx, ry, rc = (stats.rankdata(a) for a in (x, yv_, cov))
    A = np.c_[np.ones_like(rc), rc]
    ex = rx - A @ np.linalg.lstsq(A, rx, rcond=None)[0]
    ey = ry - A @ np.linalg.lstsq(A, ry, rcond=None)[0]
    r = np.corrcoef(ex, ey)[0, 1]
    df = len(x) - 3
    t = r * np.sqrt(df / max(1e-12, 1 - r * r))
    return r, 2 * stats.t.sf(abs(t), df)


def bh(p):
    p = np.asarray(p, float)
    q = np.full_like(p, np.nan)
    ok = ~np.isnan(p)
    pv = p[ok]
    o = np.argsort(pv)
    adj = pv[o] * len(pv) / (np.arange(len(pv)) + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    out = np.empty_like(pv)
    out[o] = np.minimum(adj, 1)
    q[ok] = out
    return q


micro = pd.read_csv(FEAT / "microstates_task.csv").set_index("subject_id").reindex(ids)
micro = micro.drop(columns=[c for c in micro if c.endswith(("n_samples", "unlabeled_frac"))])
for s_ in "ABCDE":
    micro[f"simon_minus_rest_cov_{s_}"] = micro[f"simon_cov_{s_}"] - micro[f"rest_cov_{s_}"]
conf = pd.read_csv(CONF_FILE).set_index("subject_id").reindex(ids)
spec_feats = spec[["rest_alpha_peak_cf_hz", "rest_alpha_peak_height_log10", "rest_alpha_peak_bw_hz",
                   "rest_aperiodic_exponent", "rest_aperiodic_offset_log10", "rest_n_peaks"]].copy()
spec_feats.loc[~data["rest_analysis_qc_pass"].astype(bool)] = np.nan       # P2.8 QC, as the baseline
emb = pd.DataFrame(z["embedding"], index=ids)
pcs = PCA(n_components=20, random_state=SEED).fit_transform(StandardScaler().fit_transform(emb))
labram = pd.DataFrame(pcs, index=ids, columns=[f"labram_pc{i + 1}" for i in range(20)])
beh = pd.read_csv(FEAT / "behavior.csv").set_index("subject_id").reindex(ids)[
    ["simon_rt_con", "simon_rt_inc", "simon_effect_rt", "simon_err_con", "simon_err_inc",
     "simon_effect_err", "simon_noresp_rate"]]
sets = {"microstate_K5+conflict": micro.join(conf), "spectral_P2.8": spec_feats,
        "labram_pca20": labram, "behavior (non-EEG reference)": beh,
        "demographic reference": data[["age", "sex"]]}
uni = []
for sname, X in sets.items():
    for c in X.columns:
        x = X[c].astype(float)
        ok = x.notna()
        okp = ok & is_pd
        r_all, p_all = stats.spearmanr(x[ok], data.loc[ok, "moca"])
        auc_all = roc_auc_score(y_moca[ok], x[ok])
        p_auc = stats.mannwhitneyu(x[ok & (y_moca == 1)], x[ok & (y_moca == 0)]).pvalue
        r_pd, p_pd = partial_spearman(x[okp].to_numpy(), data.loc[okp, "moca"].to_numpy(),
                                      data.loc[okp, "age"].to_numpy())
        auc_pd = roc_auc_score(y_moca[okp], x[okp])
        p_auc_pd = stats.mannwhitneyu(x[okp & (y_moca == 1)], x[okp & (y_moca == 0)]).pvalue
        uni.append({"set": sname, "feature": c, "n": int(ok.sum()), "n_pd": int(okp.sum()),
                    "rho_all": r_all, "p_rho_all": p_all, "auc_all": auc_all, "p_auc_all": p_auc,
                    "prho_pd_age": r_pd, "p_prho_pd": p_pd, "auc_pd": auc_pd, "p_auc_pd": p_auc_pd})
uni = pd.DataFrame(uni)
for pc in ("p_rho_all", "p_auc_all", "p_prho_pd", "p_auc_pd"):
    uni["q" + pc[1:]] = uni.groupby("set")[pc].transform(bh)
uni.to_csv(OUT / "univariate_scan.csv", index=False)
for sname in sets:
    u = uni[uni.set == sname]
    print(f"\n-- {sname}: {len(u)} features; min q: rho_all {u.q_rho_all.min():.3f}, auc_all {u.q_auc_all.min():.3f}, "
          f"prho_pd {u.q_prho_pd.min():.3f}, auc_pd {u.q_auc_pd.min():.3f}; "
          f"n with q<0.05 (any test): {int((u[['q_rho_all', 'q_auc_all', 'q_prho_pd', 'q_auc_pd']] < 0.05).any(axis=1).sum())}")
    top = u.assign(best=u[["p_rho_all", "p_prho_pd"]].min(axis=1)).nsmallest(10, "best")
    print(top[["feature", "n", "rho_all", "p_rho_all", "q_rho_all", "auc_all", "q_auc_all",
               "prho_pd_age", "p_prho_pd", "q_prho_pd", "auc_pd", "q_auc_pd"]].round(3).to_string(index=False))

# =============================================================================================
hdr("5. Diagnosis confound: out-of-fold probabilities scored within PD and within controls")
lab_oof, lab_fid, _ = run_cv(ids, emb.set_axis([f"e{i}" for i in range(emb.shape[1])], axis=1), y_moca, pca=20)
lab_oof_d, _, _ = run_cv(ids, emb.set_axis([f"e{i}" for i in range(emb.shape[1])], axis=1), y_diag, pca=20)
preds = {}
for m_ in ("EEG_LogReg", "M0", "M3"):
    g = p3[(p3["sample"] == "all") & (p3.model == m_)].set_index("subject_id").loc[ids]
    preds[f"{m_} (MoCA-trained, 20-rep avg)"] = g["prob"]
    preds[f"{m_} (MoCA-trained, repeat 1)"] = g["prob_repeat1"]
preds["EEGNet (MoCA-trained, repeat 1)"] = e[e.target == "moca"].set_index("subject_id").loc[ids, "prob"]
preds["LaBraM probe (MoCA-trained, 20-rep avg, refit)"] = pd.Series(lab_oof.mean(0), index=ids)
preds["Spectral (MoCA-trained, 20-rep avg, refit; QC 110)"] = pd.Series(spec_oof.mean(0), index=qc)
preds["EEGNet (PD-trained, repeat 1)"] = e[e.target == "diagnosis"].set_index("subject_id").loc[ids, "prob"]
preds["EEG_LogReg (PD-trained, 20-rep avg)"] = pd.read_csv(FEAT / "p4b_logistic_diagnosis_oof.csv").set_index("subject_id").loc[ids, "prob_cv20"]
preds["LaBraM probe (PD-trained, 20-rep avg, refit)"] = pd.Series(lab_oof_d.mean(0), index=ids)
preds["group label itself (PD = 1)"] = data["group"].astype(float)
conf_rows = []
for name, p in preds.items():
    row = {"prediction": name}
    for sname, mask in (("all", pd.Series(True, index=ids)), ("PD", is_pd), ("Control", ~is_pd)):
        sid = [s for s in p.index if mask.loc[s]]
        yy = y_moca.loc[sid]
        row[f"n_{sname}"] = f"{len(sid)} ({int(yy.sum())} imp)"
        row[f"auc_moca_{sname}"] = roc_auc_score(yy, p.loc[sid]) if 0 < yy.sum() < len(yy) else np.nan
    row["auc_PD_vs_ctrl"] = roc_auc_score(y_diag.loc[p.index], p) if "group" not in name else 1.0
    pd_sid = [s for s in p.index if is_pd.loc[s]]
    row["rho_moca_PD"] = stats.spearmanr(p.loc[pd_sid], data.loc[pd_sid, "moca"])[0]
    conf_rows.append(row)
conf_tab = pd.DataFrame(conf_rows)
print(conf_tab.round(3).to_string(index=False))
conf_tab.to_csv(OUT / "diagnosis_confound.csv", index=False)
# within-PD fold balance (Phase 3 within-PD models use the 135 folds restricted to PD)
fpd = folds[folds.subject_id.isin(data.index[is_pd])].merge(y_moca.rename("y"), left_on="subject_id", right_index=True)
b = fpd.groupby(["repeat", "fold"]).y.agg(["size", "sum"])
print(f"\nwithin-PD folds (restricted from 135): size {b['size'].min()}-{b['size'].max()}, impaired {b['sum'].min()}-{b['sum'].max()}, "
      f"impaired fraction {(b['sum'] / b['size']).min():.2f}-{(b['sum'] / b['size']).max():.2f}")
pe = (y_moca[is_pd].mean(), y_moca[~is_pd].mean())
print(f"P(impaired | PD) = {pe[0]:.2f}, P(impaired | control) = {pe[1]:.2f}; "
      f"AUC for MoCA < 26 of a perfect PD detector = {roc_auc_score(y_moca, data['group']):.3f}")

# =============================================================================================
hdr("6. MoCA distribution near the cutoff (135 Phase 3 subjects)")
mc = data["moca"]
for lo, hi in ((24, 27), (25, 26), (23, 28)):
    print(f"MoCA {lo}-{hi}: {int(mc.between(lo, hi).sum())} of 135 ({mc.between(lo, hi).mean():.0%}); "
          f"PD {int(mc[is_pd].between(lo, hi).sum())}/{int(is_pd.sum())}, control {int(mc[~is_pd].between(lo, hi).sum())}/{int((~is_pd).sum())}")
print(pd.crosstab(mc.astype(int), data["group"].map({1: "PD", 0: "Control"})).T.to_string())
# What AUC would a feature with true Spearman rho with continuous MoCA give for the binary cut?
rng = np.random.default_rng(SEED)
m_obs = mc.to_numpy()
print("\nSimulated AUC for MoCA < 26 given a score with rank correlation rho to observed MoCA (n = 135, 2000 sims):")
for rho in (0.1, 0.2, 0.3, 0.34, 0.5):
    a = []
    for _ in range(2000):
        zm = stats.norm.ppf((stats.rankdata(m_obs + rng.uniform(-0.01, 0.01, len(m_obs))) - 0.5) / len(m_obs))
        r = np.corrcoef(zm, zm)[0, 1] * rho
        s = r * zm + np.sqrt(1 - r ** 2) * rng.standard_normal(len(zm))
        a.append(roc_auc_score((m_obs < 26).astype(int), -s))
    print(f"  rho {rho:.2f}: AUC mean {np.mean(a):.3f}, 2.5-97.5% [{np.percentile(a, 2.5):.3f}, {np.percentile(a, 97.5):.3f}]")
print(f"\nwrote {OUT.relative_to(REPO)}/ (git-ignored)")
