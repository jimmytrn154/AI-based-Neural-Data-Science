"""P2.4 Step 1: freeze the B8-eligible subject sample and reproduce B7/B8 on exactly those subjects.

No permutation / surrogate tests here. Original model, test and FDR-family definitions are reused by importing the
B7/B8/stats functions (the modules only run analyses under `if __name__ == "__main__"`, so importing has no side effects).

Outputs (only):  results/P2_4/p2_4_fixed_subjects.csv, results/P2_4/p2_4_reproduced_results.csv, figures/P2_4/*.png
Verification:    printed to the terminal. Original results are read from results/task/B7_conflict_state_contrast.csv and
                 results/task/b8_adjusted_tests_task.csv when present; otherwise the unmodified B7/B8 scripts are run with
                 their default settings inside a temporary copy of the project (nothing is written to the project).
Run:             python src/P2_4_prepare_fixed_sample.py
"""
from __future__ import annotations

import shutil, subprocess, sys, tempfile
from pathlib import Path

import numpy as np, pandas as pd
from scipy import stats as sps

SRC = Path(__file__).resolve().parent; ROOT = SRC.parent
sys.path.insert(0, str(SRC))
import B7_conflict_state_contrast as B7  # noqa: E402
import B8_conflict_group_windows as B8  # noqa: E402
from stats import ALPHA, fdr_bh  # noqa: E402

RES, FIG = ROOT / "results" / "P2_4", ROOT / "figures" / "P2_4"
ORIG_B7, ORIG_B8 = ROOT / "results" / "task" / "B7_conflict_state_contrast.csv", ROOT / "results" / "task" / "b8_adjusted_tests_task.csv"
TOL_EST, TOL_P = 1e-10, 1e-10
Z975 = sps.norm.ppf(0.975)


# ---------------------------------------------------------------- 1. fixed sample
def fixed_sample() -> pd.DataFrame:
    conflict, subjects = pd.read_csv(ROOT / "data" / "conflict.csv"), pd.read_csv(ROOT / "data" / "subjects.csv")
    for name, t in (("conflict.csv", conflict), ("subjects.csv", subjects)):
        if t.subject_id.duplicated().any(): raise ValueError(f"duplicate subject_id in {name}")
    data = B8.load_data("conflict.csv", simon_qc=True)  # exact B8 selection: QC ok/partial, PD/Control, F/M, numeric age
    merged = conflict.merge(subjects, on="subject_id", how="left")
    dropped = merged[~merged.subject_id.isin(data.subject_id)]
    reasons = np.select([merged.group.isna(), ~merged.trials_simon.isin(["ok", "partial"]), ~merged.group.isin(B8.GROUPS),
                         ~merged.gender.isin(["F", "M"]), pd.to_numeric(merged.age, errors="coerce").isna()],
                        ["not in subjects.csv", "Simon QC", "group", "gender not F/M", "age missing"], "")
    print(f"[sample] conflict.csv: {len(conflict)} subjects | after B8 criteria: {len(data)} "
          f"(PD {int((data.group == 'PD').sum())}, Control {int((data.group == 'Control').sum())})")
    for sid in dropped.subject_id: print(f"[sample]   excluded {sid}: {reasons[merged.subject_id.eq(sid).to_numpy()][0]} "
                                         f"(gender={merged.loc[merged.subject_id == sid, 'gender'].iloc[0]})")
    id_group = data.subject_id.str.extract(r"sub-([PC])", expand=False).map({"P": "PD", "C": "Control"})
    if not id_group.eq(data.group).all(): raise ValueError("subjects.csv group disagrees with the ID prefix used by B7")
    conflict_cols = [c for c in conflict.columns if B7.COL_PATTERN.match(c)]
    miss = data[conflict_cols].isna().sum(); print(f"[sample] missing conflict values in fixed sample: {int(miss.sum())}" + (f" -> {miss[miss > 0].to_dict()}" if miss.sum() else ""))
    fixed = data[["subject_id", "group", "age", "gender", "trials_simon"] + conflict_cols].sort_values("subject_id").reset_index(drop=True)
    for w in B8.WINDOWS: fixed[f"{w}_D_E_minus_C"] = fixed[f"simon_conflict_{w}_E"] - fixed[f"simon_conflict_{w}_C"]
    return fixed


# ---------------------------------------------------------------- 2. B7 on fixed sample (original functions, unadjusted M2)
def run_b7(conflict_like: pd.DataFrame) -> pd.DataFrame:
    """Replicates B7.run() without file output; group from the data, no age/sex (original default, no --clinical)."""
    df = B7.add_group(conflict_like); rows = []
    for w in sorted(B7.find_windows(df), key=list(B8.WINDOWS).index):
        long = B7.to_long(df, w)
        for func in (B7.m1_fixed_effects, B7.m2_group_interaction, B7.wilcoxon_check): rows.append({**func(long), "window": w})
    return fdr_bh(pd.DataFrame(rows), p_col="p_value", family_col="test", alpha=ALPHA)


# ---------------------------------------------------------------- 3. B8 on fixed sample (original functions and RNG order)
def run_b8(data: pd.DataFrame):
    long = B8.to_long(data); rng = np.random.default_rng(B8.SEED); tests, gmeans, wmeans = [], [], []
    for w in B8.WINDOWS:
        wdf = long[long.window == w]
        for f in B8.FEATURES:
            for g in B8.GROUPS:
                x = wdf.loc[wdf.group == g, f].dropna().to_numpy(float); r = B8.test_vs_zero(x, rng)
                tests.append({"family": "vs_zero_12", "analysis": "unadjusted_vs_zero", "window": w, "group": g, "feature": f, "n_subjects": r["n"],
                              "estimate": r["mean"], "p_value": r["p_value"], "ci_low": r["boot_ci_low"], "ci_high": r["boot_ci_high"],
                              "statistic": sps.ttest_1samp(x, 0).statistic if len(x) >= 3 else np.nan, "statistic_name": "t", "df": len(x) - 1})
            t, m = B8.group_regression(wdf, f)
            tests.append({"family": "group_6", "analysis": "adjusted_group", "window": w, "feature": f, **t}); gmeans += [{"window": w, "feature": f, **x} for x in m]
    for f in B8.FEATURES:
        t, m = B8.interaction_regression(long, f)
        tests.append({"family": "interaction_3", "analysis": "group_window_interaction", "window": "theta_minus_n2", "feature": f, **t}); wmeans += [{"feature": f, **x} for x in m]
    tests = B8.fdr_by_family(pd.DataFrame(tests))
    reg = tests.family != "vs_zero_12"  # Wald z recovered from the normal-theory CI; kept only if it reproduces the p-value
    z = tests.estimate / ((tests.ci_high - tests.ci_low) / (2 * Z975))
    ok = reg & np.isclose(2 * sps.norm.sf(z.abs()), tests.p_value, rtol=1e-6, atol=1e-12)
    tests.loc[ok, "statistic"], tests.loc[ok, "statistic_name"] = z[ok], "z"
    if (reg & ~ok).any(): print("[warn] Wald z could not be recovered for some regression rows; statistic left blank")
    return long, tests, pd.DataFrame(gmeans), pd.DataFrame(wmeans)


# ---------------------------------------------------------------- 4. original outputs
def original_outputs() -> tuple[pd.DataFrame, pd.DataFrame, str]:
    if ORIG_B7.exists() and ORIG_B8.exists(): return pd.read_csv(ORIG_B7), pd.read_csv(ORIG_B8), "existing project result files"
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp); (t / "src").mkdir(); (t / "data").mkdir()
        for f in ("B7_conflict_state_contrast.py", "B8_conflict_group_windows.py", "stats.py"): shutil.copy(SRC / f, t / "src" / f)
        for f in ("conflict.csv", "subjects.csv"): shutil.copy(ROOT / "data" / f, t / "data" / f)
        for script in ("B7_conflict_state_contrast.py", "B8_conflict_group_windows.py"):
            subprocess.run([sys.executable, str(t / "src" / script)], cwd=t, check=True, capture_output=True, text=True)
        return pd.read_csv(t / "results" / "B7_conflict_state_contrast.csv"), pd.read_csv(t / "results" / "task" / "b8_adjusted_tests_task.csv"), \
            "unmodified B7/B8 scripts re-run with default settings in a temporary project copy"


# ---------------------------------------------------------------- 5. combined table + comparison
def combine(b7: pd.DataFrame, b8: pd.DataFrame, o7: pd.DataFrame, o8: pd.DataFrame, fixed: pd.DataFrame) -> pd.DataFrame:
    n = fixed.group.value_counts()
    b7 = b7.merge(o7[["window", "test", "n", "estimate", "p_value", "p_fdr"]].add_prefix("original_").rename(columns={"original_window": "window", "original_test": "test"}), on=["window", "test"], how="left")
    b7 = b7.assign(analysis="B7", family=b7.test, feature="D_E_minus_C", group=np.where(b7.test == "M2_OLS_diff_by_group", "PD-Control", "All"),
                   n_pd=int(n.get("PD", 0)), n_control=int(n.get("Control", 0)),
                   statistic=b7.t_stat.fillna(b7.w_stat), statistic_name=b7.test.map({"Wilcoxon_paired": "W", "M1_OLS_subjectFE": "t", "M2_OLS_diff_by_group": "z (HC3)"}),
                   ci_method=np.where(b7.test == "Wilcoxon_paired", "none", np.where(b7.test == "M2_OLS_diff_by_group", "HC3 Wald (normal)", "OLS t")),
                   covariates=b7.covariates.fillna("none"),
                   estimate_type=b7.test.map({"M1_OLS_subjectFE": "mean(delta_E - delta_C)", "M2_OLS_diff_by_group": "PD - Control coef", "Wilcoxon_paired": "median(delta_E - delta_C)"}))
    key = ["family", "window", "group", "feature"]
    o8 = o8.assign(group=o8.group.fillna("")); b8 = b8.assign(group=b8.group.fillna(""))
    b8 = b8.merge(o8[key + ["n_subjects", "estimate", "p_value", "p_fdr"]].rename(columns={"n_subjects": "original_n", "estimate": "original_estimate", "p_value": "original_p_value", "p_fdr": "original_p_fdr"}), on=key, how="left")
    b8 = b8.assign(analysis="B8", test=b8.analysis, n=b8.n_subjects, term=b8.family.map({"vs_zero_12": "mean vs 0", "group_6": "PD (vs Control)", "interaction_3": "PD x theta"}),
                   group=b8.group.replace("", "PD-Control"), covariates=np.where(b8.family == "vs_zero_12", "none", "age+male"),
                   ci_method=b8.family.map({"vs_zero_12": "bootstrap percentile (2000, seed 42)", "group_6": "HC3 Wald (normal)", "interaction_3": "subject-cluster Wald (normal)"}),
                   estimate_type=b8.family.map({"vs_zero_12": "group mean", "group_6": "PD - Control coef", "interaction_3": "PD x theta coef"}))
    for t in (b7, b8):
        t["n_pd"] = [int(fixed.group.eq("PD").sum())] * len(t) if "n_pd" not in t else t.n_pd
        t["n_control"] = [int(fixed.group.eq("Control").sum())] * len(t) if "n_control" not in t else t.n_control
    b8.loc[b8.group == "PD", "n_control"], b8.loc[b8.group == "Control", "n_pd"] = 0, 0
    cols = ["analysis", "family", "test", "term", "window", "feature", "group", "covariates", "n", "n_pd", "n_control", "estimate_type", "estimate", "ci_low", "ci_high", "ci_method",
            "statistic", "statistic_name", "df", "p_value", "p_fdr", "reject_fdr", "original_n", "original_estimate", "original_p_value", "original_p_fdr"]
    out = pd.concat([b7, b8], ignore_index=True)[cols]
    out["diff_estimate"], out["diff_p_value"] = out.estimate - out.original_estimate, out.p_value - out.original_p_value
    return out


def verify(out: pd.DataFrame, fixed: pd.DataFrame, b7_ids: set, b8_ids: set, source: str) -> None:
    print(f"\n[verify] original results: {source}")
    print(f"[verify] fixed sample: {len(fixed)} subjects, unique IDs: {fixed.subject_id.is_unique}, B7 IDs == B8 IDs == fixed: {b7_ids == b8_ids == set(fixed.subject_id)}")
    fam = out.groupby(["analysis", "family"]).size(); print("[verify] FDR families (tests per family):", {f"{a}:{f}": int(k) for (a, f), k in fam.items()})
    exp = {("B7", "M1_OLS_subjectFE"): 2, ("B7", "M2_OLS_diff_by_group"): 2, ("B7", "Wilcoxon_paired"): 2, ("B8", "vs_zero_12"): 12, ("B8", "group_6"): 6, ("B8", "interaction_3"): 3}
    print(f"[verify] families match original definitions: {fam.to_dict() == exp}")
    expected = np.where(out.group.isin(["All", "PD-Control"]), out.n_pd + out.n_control, np.where(out.group == "PD", out.n_pd, out.n_control))
    short = out[out.n.astype(int) < expected]
    print(f"[verify] tests with fewer observations than the fixed sample (missing features): {len(short)}" + (f" -> {short[['analysis', 'family', 'window', 'feature', 'group', 'n']].values.tolist()}" if len(short) else ""))
    b8 = out[out.analysis == "B8"]
    ok8 = (b8.diff_estimate.abs().max() <= TOL_EST) and (b8.diff_p_value.abs().max() <= TOL_P) and (b8.p_fdr - b8.original_p_fdr).abs().max() <= TOL_P and (b8.n == b8.original_n).all()
    print(f"[verify] B8 reproduced within tolerance (|Δestimate|, |Δp|, |Δp_fdr| <= {TOL_P:g}, same N): {ok8} "
          f"(max |Δest| = {b8.diff_estimate.abs().max():.2e}, max |Δp| = {b8.diff_p_value.abs().max():.2e})")
    b7 = out[out.analysis == "B7"]
    print("[verify] B7 fixed sample vs original (original uses all conflict.csv rows, no QC/demographic filter, group from ID prefix):")
    for _, r in b7.iterrows():
        flip = "  <-- FDR decision changed" if (r.p_fdr < ALPHA) != (r.original_p_fdr < ALPHA) else ""
        print(f"    {r.window:5s} {r.test:22s} N {int(r.original_n)}->{int(r.n)}  est {r.original_estimate:+.5f}->{r.estimate:+.5f}  p {r.original_p_value:.4g}->{r.p_value:.4g}  q {r.original_p_fdr:.4g}->{r.p_fdr:.4g}{flip}")


def main() -> None:
    RES.mkdir(parents=True, exist_ok=True); FIG.mkdir(parents=True, exist_ok=True)
    fixed = fixed_sample(); ids = frozenset(fixed.subject_id)  # frozen before any analysis
    conflict = pd.read_csv(ROOT / "data" / "conflict.csv")
    b7_input = conflict[conflict.subject_id.isin(ids)].merge(fixed[["subject_id", "group"]], on="subject_id")
    b7 = run_b7(b7_input)
    b8_input = B8.load_data("conflict.csv", simon_qc=True); b8_input = b8_input[b8_input.subject_id.isin(ids)].reset_index(drop=True)
    long, b8, gmeans, wmeans = run_b8(b8_input)
    o7, o8, source = original_outputs()
    out = combine(b7, b8, o7, o8, fixed)
    fixed.to_csv(RES / "p2_4_fixed_subjects.csv", index=False); out.to_csv(RES / "p2_4_reproduced_results.csv", index=False)
    B7.plot_figures(B7.add_group(b7_input), b7, FIG)
    B8.plot_within(gmeans, b8, FIG / "b8_within_window_groups_P2_4.png"); B8.plot_profiles(wmeans, b8, FIG / "b8_group_window_profiles_P2_4.png")
    verify(out, fixed, set(b7_input.subject_id), set(b8_input.subject_id), source)
    with pd.option_context("display.width", 220, "display.float_format", "{:.4g}".format, "display.max_rows", 50):
        print("\n[results] reproduced on fixed sample:\n" + out[["analysis", "family", "window", "feature", "group", "n", "estimate", "statistic", "p_value", "p_fdr", "reject_fdr"]].to_string(index=False))
    print(f"\nSaved: {RES / 'p2_4_fixed_subjects.csv'}\n       {RES / 'p2_4_reproduced_results.csv'}\n       figures in {FIG}")


if __name__ == "__main__":
    main()
