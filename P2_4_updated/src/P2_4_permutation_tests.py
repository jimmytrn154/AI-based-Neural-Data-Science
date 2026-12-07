"""P2.4 Steps 2–4: Freedman–Lane permutation, max-statistic FWER correction and within-subject sign-flip tests.

Features per window (N2, theta): delta_C = P(C|I) - P(C|Cg), delta_E = P(E|I) - P(E|Cg), D_E_minus_C = delta_E - delta_C.

A. Freedman–Lane (6 tests, B8 group_6):  Y ~ 1 + PD + age + male, OLS, HC3-studentized PD statistic. Reduced model Y ~ 1 + age + male;
   Y* = Yhat0 + e0[pi_b]. One subject permutation pi_b per iteration is applied to all six outcomes (common complete-case sample).
B. Max-statistic FWER over the same six tests: T_max_b = max_j |t*_bj|; p_FWER_j = (1 + #{T_max_b >= |t_obs_j|}) / (B + 1).
C. Covariate-adjusted sign-flip (18 tests) for All / PD / Control, subject-level contrasts d_i (Incongruent - Congruent):
   d ~ 1 + age_c + male_c (All: + pd_c), covariates centred within the tested population, so the intercept is the mean conflict
   effect at the population's mean age and sex mix; HC3-studentized intercept. Null (sign-flip with nuisance, Freedman–Lane form,
   Winkler et al. 2014): reduced model d ~ age_c + male_c (no intercept), d* = Zc g_hat + s_i^(b) e0_i, refit, record t of the
   intercept. One sign per subject per iteration shared by all six features. BH-FDR families: 'vs_zero_12' (PD + Control) and
   'all_subjects_6'. The unadjusted one-sample sign-flip (B8 vs_zero_12 definition) is kept as comparison columns (*_unadjusted).
   --sf-adjust selects the covariates: age_sex (default), sex, none.
D. Microstate C group x window interaction (K5), Freedman–Lane. Subject-level window difference w_i = delta_C(theta) - delta_C(N2);
   the PD coefficient of w ~ 1 + PD equals the PD x theta coefficient of B8 interaction_3 (long model with PD, theta, PD x theta,
   age, male; age/sex enter as main effects only, which cancel in w_i). Primary: w ~ 1 + PD (reduced model w ~ 1, i.e. group-label
   permutation). Sensitivity: w ~ 1 + PD + age + male (= adds age x window and sex x window). HC3-studentized PD statistic,
   same subject permutations as A (seed). Single pre-specified test per row: no FWER/FDR family (fdr_family = NaN).
All p = (1 + #{|T*| >= |T_obs|}) / (B + 1).  Permutations: default_rng(seed); signs: default_rng(seed + 1) (independent stream).

Inputs : results/P2_4/p2_4_fixed_subjects.csv, results/P2_4/p2_4_reproduced_results.csv (read-only)
Outputs: results/P2_4/p2_4_permutation_tests.csv, figures/P2_4/bohyeon_p2_4_null_distributions.png, figures/P2_4/bohyeon_p2_4_sign_flip.png,
         figures/P2_4/bohyeon_p2_4_C_interaction.png
Run    : python src/P2_4_permutation_tests.py [--n-perm 10000] [--seed 42] [--sf-adjust age_sex|sex|none]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parent.parent
RES, FIG = ROOT / "results" / "P2_4", ROOT / "figures" / "P2_4"
FIXED, STEP1, STEP2 = RES / "p2_4_fixed_subjects.csv", RES / "p2_4_reproduced_results.csv", RES / "p2_4_freedman_lane_results.csv"
OUT_CSV, FIG_NULL, FIG_SF = RES / "p2_4_permutation_tests.csv", FIG / "bohyeon_p2_4_null_distributions.png", FIG / "bohyeon_p2_4_sign_flip.png"
FIG_INT = FIG / "bohyeon_p2_4_C_interaction.png"
INT_SPECS = (("none", ()), ("age+male", ("age", "male")))  # (label, covariates) for the C group x window interaction: primary (B8 definition), sensitivity
WINDOWS, FEATURES, POPS, ALPHA, TOL = ("n2", "theta"), ("delta_C", "delta_E", "D_E_minus_C"), ("All", "PD", "Control"), 0.05, 1e-8
TESTS = [(w, f) for w in WINDOWS for f in FEATURES]
WIN_LABEL = {"n2": "N2 (200–350 ms)", "theta": "Theta (400–750 ms)"}
GCOL = {"All": "0.25", "PD": "#C44E52", "Control": "#4C72B0"}


# ------------------------------------------------------------------ data
def load() -> tuple[pd.DataFrame, np.ndarray]:
    d = pd.read_csv(FIXED)
    if not d.subject_id.is_unique: raise ValueError("duplicate subject_id")
    if not set(d.group) <= {"PD", "Control"} or not set(d.gender) <= {"F", "M"} or pd.to_numeric(d.age, errors="coerce").isna().any(): raise ValueError("invalid group/gender/age")
    for w in WINDOWS:
        d[f"{w}_delta_C"], d[f"{w}_delta_E"] = d[f"simon_conflict_{w}_C"], d[f"simon_conflict_{w}_E"]
        if not np.allclose(d[f"{w}_D_E_minus_C"], d[f"{w}_delta_E"] - d[f"{w}_delta_C"], equal_nan=True): raise ValueError(f"{w}: D_E_minus_C != delta_E - delta_C")
    cols = [f"{w}_{f}" for w, f in TESTS]; miss = d[cols].isna().any(axis=1)
    if miss.any(): print(f"[sample] WARNING: {int(miss.sum())} subjects have a missing feature -> common complete-case sample excludes {d.subject_id[miss].tolist()}")
    d = d[~miss].sort_values("subject_id").reset_index(drop=True)  # one ordered subject list for every test
    print(f"[sample] {len(d)} subjects (PD {int((d.group == 'PD').sum())}, Control {int((d.group == 'Control').sum())}); unique IDs; missing feature values: {int(miss.sum())}")
    return d, d[cols].to_numpy(float)


def design(d: pd.DataFrame, with_group: bool, covs: tuple = ("age", "male")) -> np.ndarray:
    cols = {"age": d.age.to_numpy(float), "male": (d.gender == "M").to_numpy(float)}
    return np.column_stack([np.ones(len(d))] + ([(d.group == "PD").to_numpy(float)] if with_group else []) + [cols[c] for c in covs])


def hc3_t(X: np.ndarray, Y: np.ndarray, j: int = 1):
    """Coefficient j, HC3 SE and studentized statistic for every column of Y (n x m)."""
    A = np.linalg.solve(X.T @ X, X.T); h = np.einsum("ij,ji->i", X, A)
    beta = A @ Y; E = Y - X @ beta; se = np.sqrt((A[j] ** 2) @ (E ** 2 / (1 - h)[:, None] ** 2))
    return beta[j], se, beta[j] / se


def plus_one_p(null_abs: np.ndarray, obs_abs) -> np.ndarray:
    return (1 + (null_abs >= np.asarray(obs_abs) - 1e-12).sum(axis=0)) / (len(null_abs) + 1)


# ------------------------------------------------------------------ A + B
def freedman_lane(d, Y, n_perm, seed, batch=1000, covs=("age", "male")):
    n, m = Y.shape; Xf, Xr = design(d, True, covs), design(d, False, covs)
    fit0 = Xr @ np.linalg.lstsq(Xr, Y, rcond=None)[0]; e0 = Y - fit0           # reduced model, all six outcomes at once
    rng = np.random.default_rng(seed); perms = np.stack([rng.permutation(n) for _ in range(n_perm)])
    null = np.empty((n_perm, m))
    for s in range(0, n_perm, batch):
        P = perms[s:s + batch]                                                   # (b x n): same permutation for all six outcomes
        Ystar = fit0[None] + e0[P]                                               # (b x n x m)
        null[s:s + batch] = hc3_t(Xf, Ystar.transpose(1, 0, 2).reshape(n, -1))[2].reshape(len(P), m)
    beta, se, t = hc3_t(Xf, Y)
    return perms, null, beta, se, t


# ------------------------------------------------------------------ C
def sign_flip(D: np.ndarray, signs: np.ndarray):
    """One-sample t for each column of D (n x m) and its sign-flip null; sum of squares is invariant to sign flips."""
    n = len(D); ss = (D ** 2).sum(0)
    tstat = lambda mean: mean / np.sqrt(np.maximum(ss - n * mean ** 2, 0) / (n - 1) / n)
    return tstat(D.mean(0)), tstat(signs @ D / n)


SF_COVS = {"age_sex": ("age", "male"), "sex": ("male",), "none": ()}


def sf_design(d: pd.DataFrame, covs: tuple, add_group: bool) -> np.ndarray:
    """Nuisance covariates centred within the tested population (columns: covs [+ pd])."""
    cols = {"age": d.age.to_numpy(float), "male": (d.gender == "M").to_numpy(float), "pd": (d.group == "PD").to_numpy(float)}
    use = list(covs) + (["pd"] if add_group else [])
    Z = np.column_stack([cols[c] for c in use]) if use else np.empty((len(d), 0))
    return Z - Z.mean(0) if use else Z


def sign_flip_adjusted(D: np.ndarray, Zc: np.ndarray, signs: np.ndarray, batch: int = 1000):
    """Intercept of D ~ 1 + Zc (HC3 t) and its sign-flip null with nuisance (reduced model D ~ Zc, residual sign flips)."""
    n, m = D.shape; X = np.column_stack([np.ones(n), Zc])
    b, se, t = hc3_t(X, D, j=0)
    if Zc.shape[1]: fit0 = Zc @ np.linalg.lstsq(Zc, D, rcond=None)[0]
    else: fit0 = np.zeros_like(D)
    e0 = D - fit0; null = np.empty((len(signs), m))
    for s in range(0, len(signs), batch):
        S = signs[s:s + batch]                                                       # (b x n)
        Ystar = fit0[None] + S[:, :, None] * e0[None]                                # (b x n x m)
        null[s:s + batch] = hc3_t(X, Ystar.transpose(1, 0, 2).reshape(n, -1), j=0)[2].reshape(len(S), m)
    return b, se, t, null, e0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n-perm", type=int, default=10000); ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--sf-adjust", choices=list(SF_COVS), default="age_sex", help="covariates for the sign-flip tests")
    a = ap.parse_args(); FIG.mkdir(parents=True, exist_ok=True)
    d, Y = load(); n = len(d)
    s1 = pd.read_csv(STEP1); g6 = s1[s1.family == "group_6"].set_index(["window", "feature"]); vz = s1[s1.family == "vs_zero_12"].set_index(["window", "feature", "group"])
    fixed_ids = set(pd.read_csv(FIXED).subject_id)

    # ---------------- A/B
    perms, null, beta, se, t_obs = freedman_lane(d, Y, a.n_perm, a.seed)
    p_perm = plus_one_p(np.abs(null), np.abs(t_obs)); tmax = np.abs(null).max(axis=1); p_fwer = plus_one_p(tmax[:, None], np.abs(t_obs))
    rows = []
    for j, (w, f) in enumerate(TESTS):
        fit = sm.OLS(Y[:, j], design(d, True)).fit(cov_type="HC3"); r1 = g6.loc[(w, f)]
        rows.append({"analysis": "freedman_lane", "family": "group_6 (max-statistic FWER)", "window": w, "feature": f, "group": "PD-Control",
                     "n": n, "n_pd": int((d.group == "PD").sum()), "n_control": int((d.group == "Control").sum()), "estimate": beta[j], "estimate_type": "age/sex-adjusted PD - Control (OLS)",
                     "se": se[j], "statistic_obs": t_obs[j], "statistic_name": "HC3-studentized t", "covariates": "age+male",
                     "p_parametric": fit.pvalues[1], "p_parametric_source": "HC3 normal-theory (B8)", "p_parametric_step1": r1.p_value, "p_fdr_parametric_step1": r1.p_fdr,
                     "p_perm": p_perm[j], "p_fwer_maxstat": p_fwer[j], "p_fdr_perm": np.nan, "fdr_family": "",
                     "n_perm": a.n_perm, "seed": a.seed, "p_perm_mc_se": np.sqrt(p_perm[j] * (1 - p_perm[j]) / a.n_perm), "_fit_b": fit.params[1], "_fit_t": fit.tvalues[1], "_s1_b": r1.estimate, "_s1_t": r1.statistic})

    # ---------------- D (microstate C group x window interaction, Freedman–Lane)
    w_int = (d.theta_delta_C - d.n2_delta_C).to_numpy(float); pdm = (d.group == "PD").to_numpy(); r_b8 = s1[(s1.family == "interaction_3") & (s1.feature == "delta_C")].iloc[0]
    int_null, int_chk = {}, {}
    for lab, cv in INT_SPECS:
        perms_i, null_i, b_i, se_i, t_i = freedman_lane(d, w_int[:, None], a.n_perm, a.seed, covs=cv); pp_i = plus_one_p(np.abs(null_i), np.abs(t_i))
        fit = sm.OLS(w_int, design(d, True, cv)).fit(cov_type="HC3"); int_null[lab] = null_i[:, 0]; int_chk[lab] = (perms_i, null_i, cv)
        rows.append({"analysis": "freedman_lane_interaction", "family": "C_group_x_window" + ("" if not cv else " (sensitivity)"), "window": "theta_minus_n2", "feature": "delta_C", "group": "PD-Control",
                     "n": n, "n_pd": int(pdm.sum()), "n_control": int((~pdm).sum()), "estimate": b_i[0],
                     "estimate_type": "PD x theta: (PD - Control in theta) - (PD - Control in N2) of delta_C" + (" (B8 interaction_3 definition)" if not cv else ", + age x window, sex x window"),
                     "se": se_i[0], "statistic_obs": t_i[0], "statistic_name": "HC3-studentized t", "covariates": lab,
                     "p_parametric": fit.pvalues[1], "p_parametric_source": "HC3 normal-theory (w ~ 1 + PD" + (" + age + male)" if cv else ")"),
                     "p_parametric_step1": r_b8.p_value if not cv else np.nan, "p_fdr_parametric_step1": r_b8.p_fdr if not cv else np.nan,
                     "p_perm": pp_i[0], "p_fwer_maxstat": np.nan, "p_fdr_perm": np.nan, "fdr_family": "", "n_perm": a.n_perm, "seed": a.seed,
                     "p_perm_mc_se": np.sqrt(pp_i[0] * (1 - pp_i[0]) / a.n_perm), "skewness": stats.skew(w_int - design(d, False, cv) @ np.linalg.lstsq(design(d, False, cv), w_int, rcond=None)[0]),
                     "mean_pd_raw": w_int[pdm].mean(), "mean_control_raw": w_int[~pdm].mean(), "_fit_b": fit.params[1], "_fit_t": fit.tvalues[1], "_s1_b": r_b8.estimate if not cv else np.nan, "_s1_t": np.nan})

    # ---------------- C (covariate-adjusted sign-flip; unadjusted kept for comparison)
    sign_rng = np.random.default_rng(a.seed + 1); signs = sign_rng.choice(np.array([-1.0, 1.0]), size=(a.n_perm, n))  # (B x n): one sign per subject, shared by all six features
    covs = SF_COVS[a.sf_adjust]; sf_nulls, sf_chk = {}, {}
    for pop in POPS:
        mask = np.ones(n, bool) if pop == "All" else (d.group == pop).to_numpy()
        Dp, dp = Y[mask], d[mask].reset_index(drop=True); Zc = sf_design(dp, covs, pop == "All")
        b, se, t_adj, tnull, e0 = sign_flip_adjusted(Dp, Zc, signs[:, mask]); sf_nulls[pop] = tnull; sf_chk[pop] = (Dp, Zc, signs[:, mask], tnull)
        pp = plus_one_p(np.abs(tnull), np.abs(t_adj))
        t_un, tnull_un = sign_flip(Dp, signs[:, mask]); pp_un = plus_one_p(np.abs(tnull_un), np.abs(t_un))
        X = np.column_stack([np.ones(len(Dp)), Zc])
        for j, (w, f) in enumerate(TESTS):
            x = Dp[:, j]; fit = sm.OLS(x, X).fit(cov_type="HC3"); tt = stats.ttest_1samp(x, 0); r1 = vz.loc[(w, f, pop)] if pop != "All" else None
            rows.append({"analysis": "sign_flip", "family": "vs_zero_12" if pop != "All" else "all_subjects_6", "window": w, "feature": f, "group": pop,
                         "n": int(mask.sum()), "n_pd": int((dp.group == "PD").sum()), "n_control": int((dp.group == "Control").sum()),
                         "estimate": b[j], "estimate_type": "mean Incongruent - Congruent contrast at the population's mean covariates (intercept)", "se": se[j],
                         "statistic_obs": t_adj[j], "statistic_name": "HC3-studentized intercept", "covariates": "+".join(list(covs) + (["pd"] if pop == "All" else [])) or "none",
                         "p_parametric": fit.pvalues[0], "p_parametric_source": "HC3 normal-theory (intercept of d ~ 1 + centred covariates)",
                         "p_parametric_step1": r1.p_value if r1 is not None else np.nan, "p_fdr_parametric_step1": r1.p_fdr if r1 is not None else np.nan,
                         "p_perm": pp[j], "p_fwer_maxstat": np.nan, "n_perm": a.n_perm, "seed": a.seed + 1, "p_perm_mc_se": np.sqrt(pp[j] * (1 - pp[j]) / a.n_perm),
                         "skewness": stats.skew(e0[:, j]), "skewness_raw_d": stats.skew(x),
                         "estimate_unadjusted": x.mean(), "statistic_unadjusted": t_un[j], "p_parametric_unadjusted": tt.pvalue, "p_perm_unadjusted": pp_un[j],
                         "_fit_b": fit.params[0], "_fit_t": fit.tvalues[0], "_ttest_t": tt.statistic, "_s1_b": r1.estimate if r1 is not None else np.nan, "_s1_t": r1.statistic if r1 is not None else np.nan})
    res = pd.DataFrame(rows)
    sf = res.analysis == "sign_flip"; res["fdr_family"] = res.get("fdr_family", pd.Series(dtype=object)).astype(object)
    for fam in ("vs_zero_12", "all_subjects_6"):
        i = res.index[res.family == fam]; res.loc[i, "p_fdr_perm"] = multipletests(res.loc[i, "p_perm"], method="fdr_bh")[1]; res.loc[i, "fdr_family"] = fam
        res.loc[i, "p_fdr_perm_unadjusted"] = multipletests(res.loc[i, "p_perm_unadjusted"], method="fdr_bh")[1]
    res["sig_parametric_p05"] = res.p_parametric < ALPHA; res["sig_perm_p05"] = res.p_perm < ALPHA
    it = res.analysis == "freedman_lane_interaction"
    res["sig_fwer_maxstat"] = np.where(sf | it, np.nan, res.p_fwer_maxstat < ALPHA); res["sig_fdr_perm"] = np.where(sf, res.p_fdr_perm < ALPHA, np.nan)
    fl, ir = res[res.analysis == "freedman_lane"], res[it]

    # ---------------- verification
    print("\n[verify] 1. sample matches Step 1 fixed subjects:", set(d.subject_id) == fixed_ids and len(d) == len(fixed_ids))
    ok2 = np.allclose(fl._fit_b, fl._s1_b, atol=TOL) and np.allclose(fl._fit_t, fl._s1_t, atol=TOL) and np.allclose(fl.estimate, fl._fit_b, atol=TOL) and np.allclose(fl.statistic_obs, fl._fit_t, atol=TOL) and np.allclose(fl.p_parametric, fl.p_parametric_step1, atol=1e-12)
    print(f"[verify] 2. adjusted β, HC3 t and parametric p reproduce Step 1 group_6 (closed form == statsmodels): {ok2}")
    s12 = res[sf & (res.group != "All")]
    sfr = res[sf]
    print(f"[verify]    adjusted sign-flip: closed-form intercept/HC3 t == statsmodels: {np.allclose(sfr.estimate, sfr._fit_b) and np.allclose(sfr.statistic_obs, sfr._fit_t)}; "
          f"unadjusted columns == scipy one-sample t and Step 1 vs_zero_12: {np.allclose(sfr.statistic_unadjusted, sfr._ttest_t) and np.allclose(s12.estimate_unadjusted, s12._s1_b) and np.allclose(s12.p_parametric_unadjusted, s12.p_parametric_step1)}")
    Dp, Zc, Sg, tn = sf_chk["Control"]; Xc = np.column_stack([np.ones(len(Dp)), Zc]); g_ = np.linalg.lstsq(Zc, Dp, rcond=None)[0] if Zc.shape[1] else np.zeros((0, Dp.shape[1]))
    f0 = Zc @ g_ if Zc.shape[1] else np.zeros_like(Dp); ek = Dp - f0
    tc = np.array([sm.OLS(f0[:, j] + Sg[5] * ek[:, j], Xc).fit(cov_type="HC3").tvalues[0] for j in range(Dp.shape[1])])
    print(f"[verify]    spot check sign flip #5 (Control) recomputed with statsmodels: {np.allclose(tc, tn[5])}; covariates centred within population: {np.allclose(Zc.mean(0), 0)}")
    print(f"[verify] 3. one ordered subject list for all six outcomes ({Y.shape}); each iteration applies one subject permutation to all six: "
          f"{perms.shape == (a.n_perm, n) and bool((np.sort(perms, 1) == np.arange(n)).all())}; identity permutations: {int((perms == np.arange(n)).all(1).sum())}")
    chk, Xr = 3, design(d, False); fit0 = Xr @ np.linalg.lstsq(Xr, Y, rcond=None)[0]; e0 = Y - fit0
    tc = np.array([sm.OLS(fit0[:, j] + e0[perms[chk], j], design(d, True)).fit(cov_type="HC3").tvalues[1] for j in range(Y.shape[1])])
    print(f"[verify]    spot check permutation #{chk} recomputed with statsmodels: {np.allclose(tc, null[chk])}")
    lg = pd.concat([d.assign(window=w, y=d[f"{w}_delta_C"]) for w in WINDOWS], ignore_index=True); th = (lg.window == "theta").to_numpy(float); pdl = (lg.group == "PD").to_numpy(float)
    Xl = np.column_stack([np.ones(len(lg)), pdl, th, pdl * th, lg.age, (lg.gender == "M").astype(float)])
    fl8 = sm.OLS(lg.y.to_numpy(float), Xl).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(lg.subject_id)[0]})
    Xs = np.column_stack([Xl, th * lg.age, th * (lg.gender == "M")]); fls = sm.OLS(lg.y.to_numpy(float), Xs).fit()
    r0, r1_ = ir.iloc[0], ir.iloc[1]
    print(f"[verify] D. interaction (primary) PD coef of w ~ 1 + PD == B8 long-model PD x theta (refit here): {np.isclose(r0.estimate, fl8.params[3], atol=TOL)}; == Step 1 interaction_3: {np.isclose(r0.estimate, r0._s1_b, atol=1e-6)} "
          f"(cluster z here {fl8.tvalues[3]:+.4f}, Step 1 p {r0.p_parametric_step1:.6f} vs refit {fl8.pvalues[3]:.6f}); sensitivity == long model with age x window, sex x window: {np.isclose(r1_.estimate, fls.params[3], atol=TOL)}")
    for lab, (pi_, ni_, cv) in int_chk.items():
        Xf_, Xr_ = design(d, True, cv), design(d, False, cv); f0_ = Xr_ @ np.linalg.lstsq(Xr_, w_int, rcond=None)[0]
        tc_ = sm.OLS(f0_ + (w_int - f0_)[pi_[chk]], Xf_).fit(cov_type="HC3").tvalues[1]
        print(f"[verify]    interaction ({lab}): closed form == statsmodels {np.isclose(ir[ir.covariates == lab].estimate.iloc[0], ir[ir.covariates == lab]._fit_b.iloc[0]) and np.isclose(ir[ir.covariates == lab].statistic_obs.iloc[0], ir[ir.covariates == lab]._fit_t.iloc[0])}; "
              f"same permutations as A: {np.array_equal(pi_, perms)}; spot check permutation #{chk}: {np.isclose(tc_, ni_[chk, 0])}; finite null: {bool(np.isfinite(ni_).all())}")
    print(f"[verify] 4. all statistics finite: FL {bool(np.isfinite(null).all())}, sign-flip {all(np.isfinite(v).all() for v in sf_nulls.values())}")
    p2, null2, *_ = freedman_lane(d, Y, min(a.n_perm, 300), a.seed); s2 = np.random.default_rng(a.seed + 1).choice(np.array([-1.0, 1.0]), size=(min(a.n_perm, 300), n))
    print(f"[verify] 5. reproducible with seed: {np.array_equal(p2, perms[:len(p2)]) and np.array_equal(null2, null[:len(p2)]) and np.array_equal(s2, signs[:len(s2)])}")
    if STEP2.exists():
        st2 = pd.read_csv(STEP2).set_index(["window", "feature"]).loc[TESTS]
        print(f"[verify]    unadjusted FL p identical to Step 2 file: {np.allclose(st2.p_perm_freedman_lane.to_numpy(), fl.p_perm.to_numpy())}")
    print(f"[verify] 6. max-statistic from joint null (T_max over 6 synchronized statistics); p_FWER >= p_perm for all: {bool((fl.p_fwer_maxstat >= fl.p_perm - 1e-15).all())}; "
          f"T_max 95th percentile = {np.quantile(tmax, 0.95):.3f} (Bonferroni-normal {stats.norm.ppf(1 - ALPHA / 12):.3f})")
    print(f"[verify] 7. sign-flip on subject-level contrasts: one d_i per subject ({n} rows), signs shape {signs.shape} shared across 6 features")
    print("[check] sign-flip symmetry: |skewness| of flipped (reduced-model) residuals > 1: " + (", ".join(f"{r.group}/{r.window}/{r.feature} {r.skewness:+.2f}" for r in res[sf & (res.skewness.abs() > 1)].itertuples()) or "none") +
          f" (range {res[sf].skewness.min():+.2f} to {res[sf].skewness.max():+.2f})")
    chg = res[sf & ((res.p_fdr_perm < ALPHA) != (res.p_fdr_perm_unadjusted < ALPHA))]
    print(f"[check] sign-flip FDR decisions changed by covariate adjustment ({a.sf_adjust}): " + (", ".join(f"{r.group}/{r.window}/{r.feature} q {r.p_fdr_perm_unadjusted:.3f}->{r.p_fdr_perm:.3f}" for r in chg.itertuples()) or "none"))
    e0r = e0; pdm = (d.group == "PD").to_numpy()
    print("[check] FL exchangeability: reduced-residual variance ratio PD/Control: " + ", ".join(f"{w}/{f} {e0r[pdm, j].var(ddof=1) / e0r[~pdm, j].var(ddof=1):.2f}" for j, (w, f) in enumerate(TESTS))
          + f"; interaction w_i {w_int[pdm].var(ddof=1) / w_int[~pdm].var(ddof=1):.2f}")
    res = res.drop(columns=[c for c in res.columns if c.startswith("_")])
    res["fdr_family"] = res.fdr_family.replace("", np.nan); res.to_csv(OUT_CSV, index=False)

    # ---------------- figures
    crit = np.quantile(tmax, 0.95); fig, axes = plt.subplots(2, 3, figsize=(13, 7.2), sharex=True)
    for j, (w, f) in enumerate(TESTS):
        ax, r = axes[WINDOWS.index(w), FEATURES.index(f)], fl.iloc[j]
        ax.hist(null[:, j], bins=60, density=True, color="0.78", edgecolor="white", lw=0.3, label="Freedman–Lane null (t*)")
        for s in (1, -1): ax.axvline(s * crit, color="0.3", ls="--", lw=0.9, label="±95th pct of T_max (FWER .05)" if s == 1 else None)
        ax.axvline(r.statistic_obs, color="#C44E52", lw=2, label="observed t")
        sig = r.p_fwer_maxstat < ALPHA
        ax.text(0.03, 0.96, f"t_obs = {r.statistic_obs:+.2f}   β = {r.estimate:+.4f}\np_param = {r.p_parametric:.4f}\np_perm = {r.p_perm:.4f}\np_FWER(max) = {r.p_fwer_maxstat:.4f}{' *' if sig else ''}",
                transform=ax.transAxes, va="top", fontsize=8.3, fontweight="bold" if sig else "normal", bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.8", alpha=0.92))
        ax.set_title(f"{WIN_LABEL[w]} — {f}", fontsize=10.5, fontweight="bold"); ax.set_xlim(-5, 5); ax.spines[["top", "right"]].set_visible(False)
        if w == "theta": ax.set_xlabel("HC3-studentized PD coefficient")
        if f == "delta_C": ax.set_ylabel("Density")
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.945), ncol=3, frameon=False, fontsize=8.5)
    fig.suptitle(f"Age/sex-adjusted PD − Control: Freedman–Lane permutation with max-statistic FWER (N = {n}, B = {a.n_perm:,}, seed {a.seed})", fontsize=12, fontweight="bold")
    fig.text(0.5, 0.005, "p_param: HC3 normal theory. p_perm: unadjusted Freedman–Lane. p_FWER(max): max-|t| over the 6 tests with one shared subject permutation per iteration; * p_FWER < .05.", ha="center", fontsize=7.8, color="0.35")
    fig.tight_layout(rect=(0, 0.03, 1, 0.91)); fig.savefig(FIG_NULL, dpi=300); plt.close(fig)

    s = res[res.analysis == "sign_flip"]; fig, axes = plt.subplots(1, 2, figsize=(14, 5.8), sharex=True, sharey=True)
    for k, w in enumerate(WINDOWS):
        ax = axes[k]; ylab = []
        for i, f in enumerate(FEATURES):
            for g_i, g in enumerate(POPS):
                r = s[(s.window == w) & (s.feature == f) & (s.group == g)].iloc[0]; y = -(i * 4 + g_i); h = 1.959964 * r.se
                ax.errorbar(r.estimate, y, xerr=h, fmt="o", color=GCOL[g], ms=6, capsize=3, lw=1.5)
                sig = r.p_fdr_perm < ALPHA
                ax.text(1.02, y, f"p={r.p_perm:.4f}  q={r.p_fdr_perm:.3f}{' *' if sig else ''}", transform=ax.get_yaxis_transform(), va="center", fontsize=7.8, fontweight="bold" if sig else "normal")
                ylab.append((y, f"{f} — {g} (n={r.n})"))
        ax.axvline(0, color="0.5", lw=0.8); ax.set_yticks([y for y, _ in ylab], [l for _, l in ylab], fontsize=8); ax.tick_params(axis="y", labelleft=(k == 0))
        ax.set_title(WIN_LABEL[w], fontsize=11, fontweight="bold"); ax.set_xlabel("Mean contrast, Incongruent − Congruent (± 95% HC3 CI, adjusted model)"); ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(f"Within-subject sign-flip tests, adjusted for {'age and sex' if a.sf_adjust == 'age_sex' else a.sf_adjust} (All: + group); B = {a.n_perm:,}, seed {a.seed + 1}", fontsize=12, fontweight="bold")
    fig.text(0.5, 0.005, "p: two-sided sign-flip p with nuisance covariates (reduced-model residuals flipped; one sign per subject shared across features). q: BH-FDR of sign-flip p within families vs_zero_12 (PD + Control) and all_subjects_6 (All); * q < .05.", ha="center", fontsize=7.8, color="0.35")
    fig.subplots_adjust(left=0.13, right=0.86, top=0.88, bottom=0.14, wspace=0.42); fig.savefig(FIG_SF, dpi=300); plt.close(fig)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 4.8), gridspec_kw={"width_ratios": [1, 1.25]})
    for g, off in (("Control", -0.04), ("PD", 0.04)):
        m = (d.group == g).to_numpy(); mu = [d.loc[m, f"{w}_delta_C"].mean() * 100 for w in WINDOWS]; ci = [stats.t.ppf(0.975, m.sum() - 1) * d.loc[m, f"{w}_delta_C"].std(ddof=1) / np.sqrt(m.sum()) * 100 for w in WINDOWS]
        a1.errorbar(np.arange(2) + off, mu, yerr=ci, fmt="o-", color=GCOL[g], ms=7, capsize=4, lw=2, label=f"{g} (n={int(m.sum())})")
    a1.axhline(0, color="0.5", lw=0.8); a1.set_xticks([0, 1], [WIN_LABEL[w] for w in WINDOWS]); a1.set_xlim(-0.4, 1.4); a1.set_ylabel("ΔC = P(C|Inc) − P(C|Con)  (pp, mean ± 95% CI)")
    a1.set_title("Microstate C conflict effect by window (K5)", fontsize=11, fontweight="bold"); a1.legend(frameon=False, fontsize=9); a1.spines[["top", "right"]].set_visible(False)
    a2.hist(int_null["none"], bins=60, density=True, color="0.78", edgecolor="white", lw=0.3, label="Freedman–Lane null (primary)")
    for (lab, _), ls in zip(INT_SPECS, ("-", "--")):
        r = ir[ir.covariates == lab].iloc[0]; a2.axvline(r.statistic_obs, color="#C44E52", lw=2, ls=ls, label=f"observed t, covariates {lab}: t = {r.statistic_obs:+.2f}, p_perm = {r.p_perm:.4f}")
    a2.set_xlim(-5, 5); a2.set_ylim(0, a2.get_ylim()[1] * 1.45); a2.set_xlabel("HC3-studentized PD × theta coefficient"); a2.set_ylabel("Density"); a2.legend(frameon=False, fontsize=8.3, loc="upper right"); a2.spines[["top", "right"]].set_visible(False)
    r = ir.iloc[0]; a2.set_title(f"Group × window interaction: β = {r.estimate * 100:+.2f} pp (B = {a.n_perm:,})", fontsize=11, fontweight="bold")
    fig.text(0.5, 0.005, "β = (PD − Control in theta) − (PD − Control in N2) of ΔC; primary = B8 interaction_3 definition (age/sex main effects), dashed = + age × window, sex × window.", ha="center", fontsize=7.8, color="0.35")
    fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(FIG_INT, dpi=300); plt.close(fig)

    # ---------------- summary
    with pd.option_context("display.width", 220, "display.float_format", "{:.4g}".format):
        print("\n[A/B] Freedman–Lane + max-statistic (p_perm unadjusted; p_fwer_maxstat FWER-adjusted):\n" + fl[["window", "feature", "n", "estimate", "statistic_obs", "p_parametric", "p_perm", "p_fwer_maxstat"]].to_string(index=False))
        print(f"\n[C] covariate-adjusted sign-flip ({a.sf_adjust}; p_perm unadjusted for multiplicity; p_fdr_perm BH within family) vs unadjusted:\n" + s[["family", "window", "feature", "group", "n", "estimate", "statistic_obs", "p_perm", "p_fdr_perm", "estimate_unadjusted", "p_fdr_perm_unadjusted"]].to_string(index=False))
        print("\n[D] microstate C group x window interaction (Freedman–Lane):\n" + ir[["window", "feature", "covariates", "n", "estimate", "se", "statistic_obs", "p_parametric", "p_parametric_step1", "p_perm", "p_perm_mc_se", "mean_pd_raw", "mean_control_raw"]].to_string(index=False))
    dis = s[((s.p_fdr_perm_unadjusted < ALPHA) != (s.p_fdr_parametric_step1 < ALPHA)) & (s.group != "All")]
    print(f"\n[summary] FWER-significant group differences: {fl[fl.p_fwer_maxstat < ALPHA][['window', 'feature']].values.tolist()}")
    print(f"[summary] adjusted sign-flip FDR-significant: {s[s.p_fdr_perm < ALPHA][['group', 'window', 'feature']].values.tolist()}")
    print(f"[summary] vs_zero_12 FDR decision changes (unadjusted permutation vs Step 1 parametric): {dis[['group', 'window', 'feature']].values.tolist() or 'none'}")
    print(f"\nSaved: {OUT_CSV}\n       {FIG_NULL}\n       {FIG_SF}\n       {FIG_INT}")


if __name__ == "__main__":
    main()