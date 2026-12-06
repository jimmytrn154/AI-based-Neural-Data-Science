"""Shared settings and helpers for src/overall_analysis/ (Analyses 1-7).

Folder layout (ROOT = project folder):
    ROOT/data/                          inputs (never modified)
    ROOT/src/                           existing pipeline (stats.py is reused)
    ROOT/src/overall_analysis/          this module + 0X_*.py scripts
    ROOT/results/overall_analysis/      CSV outputs
    ROOT/figures/overall_analysis/      PNG outputs

Units: coverage / probability differences are in percentage points (pp).
Group contrast direction: PD - Control.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # no display needed (works in VS Code terminal on Windows)
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats as sps

# ------------------------------------------------------------------ paths
HERE = Path(__file__).resolve().parent          # ROOT/src/overall_analysis
SRC_DIR = HERE.parent                           # ROOT/src
ROOT = SRC_DIR.parent                           # ROOT
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results" / "overall_analysis"
FIGURES_DIR = ROOT / "figures" / "overall_analysis"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

if str(SRC_DIR) not in sys.path:               # reuse existing src/stats.py
    sys.path.insert(0, str(SRC_DIR))

# ------------------------------------------------------------------ settings
STATES = ["A", "B", "C", "D", "E"]

# ------------------------------------------------------------------ datasets
# K5 (default): inputs in data/, outputs in results|figures/overall_analysis/.
# K4 (with Central): condition_metrics.csv in data/K4/, outputs in
#   results|figures/overall_analysis/K4/. Subjects and the fixed sample list
#   are shared (data/subjects.csv, data/p2_4_fixed_subjects.csv).
# K4noC (without Central): data/K4_noCentral/, outputs .../overall_analysis/K4_noCentral/.
# K4 (with Central) also has Rest/Simon coverage: data/K4/microstates_task_K4.csv,
#   so Analyses 1-6 run on it. K4noC has condition data only (Analyses 4-6).
DATASETS = {
    "K5": {"states": ["A", "B", "C", "D", "E"], "cond_dir": "", "out_sub": "",
           "label": "", "cond_ylim": (5, 40), "task_file": "microstates_task.csv"},
    "K4": {"states": ["A", "B", "C", "Central"], "cond_dir": "K4", "out_sub": "K4",
           "label": "K4 (with Central)", "cond_ylim": (5, 55),
           "task_file": "microstates_task_K4.csv", "task_ylim": (5, 55), "task_xlim": (-15, 15)},
    "K4noC": {"states": ["A", "B", "C", "D"], "cond_dir": "K4_noCentral",
              "out_sub": "K4_noCentral", "label": "K4 (without Central)",
              "cond_ylim": (5, 45), "cond_xlim": (-20, 20)},
}
DATASET = "K5"
COND_DATA_DIR = DATA_DIR
TASK_FILE = "microstates_task.csv"
DATASET_LABEL = ""


def configure(dataset: str = "K5") -> None:
    """Switch state set, condition-data folder and output folders."""
    global DATASET, STATES, COND_DATA_DIR, RESULTS_DIR, FIGURES_DIR, DATASET_LABEL
    global COND_COVERAGE_YLIM, COND_FOREST_XLIM, TASK_FILE, COVERAGE_YLIM, FOREST_XLIM
    cfg = DATASETS[dataset]
    TASK_FILE = cfg.get("task_file")            # None: no Rest/Simon data
    COVERAGE_YLIM = cfg.get("task_ylim", (5, 35))
    FOREST_XLIM = cfg.get("task_xlim", (-10, 10))
    COND_COVERAGE_YLIM = cfg["cond_ylim"]
    COND_FOREST_XLIM = cfg.get("cond_xlim", (-17, 17))
    DATASET, STATES, DATASET_LABEL = dataset, list(cfg["states"]), cfg["label"]
    COND_DATA_DIR = DATA_DIR / cfg["cond_dir"]
    RESULTS_DIR = ROOT / "results" / "overall_analysis" / cfg["out_sub"]
    FIGURES_DIR = ROOT / "figures" / "overall_analysis" / cfg["out_sub"]
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Dataset {dataset}: states {STATES}; condition data {COND_DATA_DIR}; "
          f"outputs {RESULTS_DIR.relative_to(ROOT)}")


def configure_from_cli(allowed=("K5", "K4", "K4noC")) -> str:
    """Read --dataset from the command line (default K5) and configure."""
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="K5", choices=list(allowed))
    dataset = ap.parse_args().dataset
    configure(dataset)
    return dataset


def title_suffix() -> str:
    return f" — {DATASET_LABEL}" if DATASET_LABEL else ""
GROUPS = ["Control", "PD"]
COLORS = {"Control": "#4C72B0", "PD": "#C44E52"}   # same in every figure
STATE_COLORS = {"A": "#8172B3", "B": "#CCB974", "C": "#64B5CD", "D": "#55A868", "E": "#937860"}
ALPHA = 0.05
N_PERM = 10_000
SEED = 20261126
SIMON_QC_PASS = {"ok", "partial"}
VALID_SEX = {"F", "M"}
SUM_TOL = 1e-6      # tolerance for sum of A-E coverage = 100
FOREST_XLIM = (-10, 10)  # common x-range (pp) for task-level forest plots
COVERAGE_YLIM = (5, 35)     # common y-range (%) for task-level group-mean panels
COND_COVERAGE_YLIM = (5, 40)   # condition/window panels (Analyses 4-6)
COND_FOREST_XLIM = (-17, 17)   # condition/window forest plots (Analyses 4-6)
COND_DELTA_XLIM = (-6, 6)      # forest plots of Inc - Con differences (Analyses 5-6)

RESULT_COLUMNS = [
    "analysis", "sample", "family", "task", "condition", "window", "state",
    "group", "contrast", "unit", "model",
    "n_PD", "n_Control", "mean_PD", "mean_Control", "sd_PD", "sd_Control",
    "estimate", "se", "ci_low", "ci_high",
    "p_raw", "p_fdr", "p_permutation", "p_fwer", "significant",
]


# ------------------------------------------------------------------ loading
def read_data(name: str, folder: Path | None = None) -> pd.DataFrame:
    """Read <folder or data>/<name>; utf-8-sig strips a BOM."""
    path = (folder or DATA_DIR) / name
    if not path.is_file():
        raise FileNotFoundError(f"{path} not found")
    return pd.read_csv(path, encoding="utf-8-sig")


def load_subjects() -> pd.DataFrame:
    s = read_data("subjects.csv")
    if s["subject_id"].duplicated().any():
        raise ValueError("Duplicate subject_id in subjects.csv")
    s["age"] = pd.to_numeric(s["age"], errors="coerce")
    return s[["subject_id", "group", "age", "gender", "trials_simon"]].copy()


def load_task_coverage() -> pd.DataFrame:
    """rest_cov_<S>, simon_cov_<S> (percent) from the dataset's task file."""
    if TASK_FILE is None:
        raise ValueError(f"Dataset {DATASET} has no Rest/Simon coverage file")
    m = read_data(TASK_FILE, COND_DATA_DIR)
    if m["subject_id"].duplicated().any():
        raise ValueError(f"Duplicate subject_id in {TASK_FILE}")
    extra = sorted({c.split("_cov_")[1] for c in m.columns if "_cov_" in c} - set(STATES))
    if extra:   # guard: never silently drop a state (wrong --dataset)
        raise ValueError(f"{TASK_FILE} has states {extra} not in {STATES}; check --dataset")
    cols = [f"{t}_cov_{s}" for t in ("rest", "simon") for s in STATES]
    missing = [c for c in cols if c not in m.columns]
    if missing:
        raise ValueError(f"{TASK_FILE} lacks {missing}")
    return m[["subject_id"] + cols].copy()


def check_coverage(frame: pd.DataFrame, task: str) -> dict:
    """Coverage rows are all-missing or complete, A-E sum to 100, values > 0."""
    cols = [f"{task}_cov_{s}" for s in STATES]
    v = frame[cols]
    complete = v.notna().all(axis=1)
    partial = v.notna().any(axis=1) & ~complete
    if partial.any():
        raise ValueError(f"{task}: partially missing coverage for "
                         f"{frame.loc[partial, 'subject_id'].tolist()}")
    sums = v[complete].sum(axis=1)
    if (sums.sub(100).abs() > SUM_TOL).any():
        raise ValueError(f"{task}: A-E coverage does not sum to 100")
    return {"task": task, "n_complete": int(complete.sum()),
            "sum_min": float(sums.min()), "sum_max": float(sums.max()),
            "min_value": float(v[complete].min().min()),
            "n_zero": int((v[complete] <= 0).sum().sum())}


def eligibility_table(subjects: pd.DataFrame, cov: pd.DataFrame) -> pd.DataFrame:
    """One row per subject with the flags used to build every task sample."""
    e = subjects.merge(cov, on="subject_id", how="left", validate="one_to_one")
    out = e[["subject_id", "group", "age", "gender", "trials_simon"]].copy()
    out["group_valid"] = e["group"].isin(GROUPS)
    out["rest_valid"] = e[[f"rest_cov_{s}" for s in STATES]].notna().all(axis=1)
    out["simon_valid"] = e[[f"simon_cov_{s}" for s in STATES]].notna().all(axis=1)
    out["simon_recorded"] = e["trials_simon"].notna()
    out["simon_qc_pass"] = e["trials_simon"].isin(SIMON_QC_PASS)
    out["covariates_valid"] = e["gender"].isin(VALID_SEX) & e["age"].notna()
    return out


def sample_log(elig: pd.DataFrame, sample: str, rules: list[tuple[str, str]]) -> pd.DataFrame:
    """Apply rules in order; first failed rule is the exclusion reason.

    rules: list of (flag column, reason text). Returns subject_id, group,
    sample, included, reason.
    """
    reason = pd.Series("", index=elig.index, dtype=object)
    for flag, text in rules:
        fail = ~elig[flag].astype(bool) & reason.eq("")
        reason[fail] = text
    detail = elig["gender"].astype(str).where(reason.str.contains("covariate"), "")
    reason = reason.where(detail.eq(""), reason + " (gender=" + detail + ")")
    return pd.DataFrame({"subject_id": elig["subject_id"], "group": elig["group"],
                         "sample": sample, "included": reason.eq(""),
                         "reason": reason})


# ------------------------------------------------------------------ stats helpers
def mean_ci(x, level: float = 0.95) -> tuple[float, float, float]:
    """Mean and t-based CI of a 1-D array (NaNs dropped)."""
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    m = x.mean()
    half = sps.t.ppf(0.5 + level / 2, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return m, m - half, m + half


def finalize(table: pd.DataFrame, sig_col: str = "p_fdr") -> pd.DataFrame:
    """Add missing schema columns, mark significance on `sig_col`, order columns."""
    out = table.copy()
    for c in RESULT_COLUMNS:
        if c not in out:
            out[c] = np.nan
    out["significant"] = out[sig_col] < ALPHA
    out["significance_basis"] = f"{sig_col} < {ALPHA}"
    extra = [c for c in out.columns if c not in RESULT_COLUMNS]
    return out[RESULT_COLUMNS + extra]


def stars(p: float) -> str:
    if not np.isfinite(p):
        return ""
    return "***" if p < .001 else "**" if p < .01 else "*" if p < .05 else ""


def save_fig(fig, name: str) -> Path:
    path = FIGURES_DIR / name
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return path


# ------------------------------------------------------------------ sample rules
# Ordered (flag, reason) rules; first failing rule = exclusion reason.
_GROUP = ("group_valid", "group not PD/Control")
_REST = ("rest_valid", "no valid Rest coverage")
_SIMON = [("simon_recorded", "no Simon recording (trials_simon missing)"),
          ("simon_qc_pass", "Simon QC fail (trials_simon = exclude)"),
          ("simon_valid", "no valid Simon coverage")]
_COV = ("covariates_valid", "invalid covariate")
SAMPLE_RULES = {
    "rest_all": [_GROUP, _REST, _COV],                  # Rest only, no Simon QC
    "simon_qc": [_GROUP, *_SIMON, _COV],                # Simon with QC
    "rest_simon_paired": [_GROUP, _REST, *_SIMON, _COV],  # both tasks valid
}


def build_samples(samples: dict[str, str]):
    """samples: {output sample name: SAMPLE_RULES key}.

    Returns (data with coverage, sample log, {name: included frame}) and
    prints N, group counts, exclusions and covariate summary per sample.
    """
    subjects, cov = load_subjects(), load_task_coverage()
    for task in ("rest", "simon"):
        print("Coverage check:", check_coverage(cov, task))
    elig = eligibility_table(subjects, cov)
    logs = pd.concat([sample_log(elig, name, SAMPLE_RULES[key])
                      for name, key in samples.items()], ignore_index=True)
    data = elig.merge(cov, on="subject_id", validate="one_to_one")
    frames = {}
    for name in samples:
        block = logs[logs["sample"].eq(name)]
        frame = data[data["subject_id"].isin(block.loc[block["included"], "subject_id"])].copy()
        frames[name] = frame
        print(f"\n[{name}] N = {len(frame)} "
              f"({frame['group'].value_counts().reindex(GROUPS).to_dict()})")
        for r in block[~block["included"]].itertuples():
            print(f"   excluded {r.subject_id} ({r.group}): {r.reason}")
        print(frame.groupby("group").agg(
            age_mean=("age", "mean"), age_sd=("age", "std"),
            n_F=("gender", lambda g: int((g == "F").sum()))).round(1).to_string())
    return data, logs, frames


def group_ols_rows(frame: pd.DataFrame, task: str, analysis: str, sample: str,
                   family: str | None = None, col_fmt: str = "{task}_cov_{state}",
                   unit: str = "pp (coverage, %)",
                   outcome: str = "cov") -> list[dict]:
    """PD - Control on col_fmt columns for every state (stats.group_linear_model)."""
    from stats import group_linear_model
    rows = []
    for state in STATES:
        col = col_fmt.format(task=task, state=state)
        fit = group_linear_model(frame, col)
        if fit["n"] != len(frame):
            raise RuntimeError(f"{col}: model used {fit['n']} of {len(frame)} rows")
        g = {k: frame.loc[frame["group"].eq(k), col] for k in GROUPS}
        rows.append({
            "analysis": analysis, "sample": sample,
            "family": family or f"{analysis}|{sample}", "task": task, "state": state,
            "contrast": "PD - Control (adjusted for age, sex)",
            "unit": unit, "model": f"OLS HC3: {outcome} ~ group + age + sex",
            "n_PD": len(g["PD"]), "n_Control": len(g["Control"]),
            "mean_PD": g["PD"].mean(), "mean_Control": g["Control"].mean(),
            "sd_PD": g["PD"].std(), "sd_Control": g["Control"].std(),
            "estimate": fit["estimate_pd_minus_control"],
            "se": (fit["ci_high"] - fit["ci_low"]) / (2 * sps.norm.ppf(0.975)),
            "ci_low": fit["ci_low"], "ci_high": fit["ci_high"],
            "p_raw": fit["p_value"]})
    return rows


def fdr_table(rows: list[dict]) -> pd.DataFrame:
    """BH-FDR within the 'family' column (stats.fdr_bh), then schema."""
    from stats import fdr_bh
    table = fdr_bh(pd.DataFrame(rows), p_col="p_raw", family_col="family")
    return finalize(table.drop(columns="reject_fdr"))


def plot_group_comparison(table: pd.DataFrame, primary: pd.DataFrame, task: str,
                          sample_labels: dict[str, str], title: str, fname: str,
                          xlim: tuple[float, float] | None = None):
    """Left: group mean ± 95% CI (first sample). Right: forest of PD - Control.

    sample_labels: ordered {sample name: legend label}; first = primary.
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2),
                                   gridspec_kw={"width_ratios": [1.15, 1]})
    x = np.arange(len(STATES))
    for i, grp in enumerate(GROUPS):
        m, lo, hi = map(np.array, zip(*[
            mean_ci(primary.loc[primary["group"].eq(grp), f"{task}_cov_{s}"])
            for s in STATES]))
        ax1.errorbar(x + (i - 0.5) * 0.25, m, yerr=[m - lo, hi - m], fmt="o",
                     color=COLORS[grp], capsize=3,
                     label=f"{grp} (n={int(primary['group'].eq(grp).sum())})")
    ax1.set_xticks(x, STATES)
    ax1.set_xlabel("Microstate")
    ax1.set_ylabel(f"{task.capitalize()} coverage (%)")
    ax1.set_ylim(COVERAGE_YLIM)
    ax1.set_title("Group mean ± 95% CI (primary sample)")
    ax1.legend(frameon=False)

    styles = [("o", "black", "full"), ("s", "gray", "none")]
    y = np.arange(len(STATES))[::-1]
    for j, (name, label) in enumerate(sample_labels.items()):
        mk, col, fill = styles[j]
        b = table[table["sample"].eq(name)].set_index("state").loc[STATES]
        yy = y + (0.15 if j == 0 else -0.15) * (len(sample_labels) > 1)
        ax2.errorbar(b["estimate"], yy, xerr=[b["estimate"] - b["ci_low"],
                     b["ci_high"] - b["estimate"]], fmt=mk, color=col,
                     fillstyle=fill, capsize=3,
                     label=f"{label} (N={int(b['n_PD'].iloc[0] + b['n_Control'].iloc[0])})")
        for k, s in enumerate(STATES):
            if stars(b.loc[s, "p_fdr"]):
                ax2.text(b.loc[s, "ci_high"] + 0.2, yy[k], stars(b.loc[s, "p_fdr"]),
                         va="center")
    ax2.axvline(0, color="black", lw=0.8)
    if xlim:
        ax2.set_xlim(xlim)
    ax2.set_yticks(y, STATES)
    ax2.set_xlabel("PD − Control (pp), adjusted for age and sex")
    ax2.set_title("Adjusted group difference, 95% CI (HC3)")
    ax2.legend(frameon=False, fontsize=8, loc="lower right")
    fig.text(0.5, -0.02, f"BH-FDR within {len(STATES)} states per sample: * p<.05, ** p<.01, "
             "*** p<.001. No marker = not significant after FDR.", ha="center", fontsize=8)
    fig.suptitle(title, fontsize=12)
    fig.tight_layout()
    return save_fig(fig, fname)


# ------------------------------------------------------------------ within-group test
def centered_covariates(frame: pd.DataFrame) -> np.ndarray:
    """[age, male] centred within `frame`; columns without variance dropped."""
    z = np.column_stack([frame["age"].to_numpy(float),
                         frame["gender"].eq("M").to_numpy(float)])
    z = z - z.mean(axis=0)
    return z[:, z.std(axis=0) > 0]


def _hc3_intercept_t(X: np.ndarray, Y: np.ndarray):
    """Intercept estimate, HC3 SE and t for Y (..., n, S) on fixed X (n, p)."""
    XtX_inv = np.linalg.inv(X.T @ X)
    A = XtX_inv @ X.T                                  # (p, n)
    h = np.einsum("ij,ji->i", X, A)                    # leverages
    beta = np.einsum("pn,...ns->...ps", A, Y)
    resid = Y - np.einsum("np,...ps->...ns", X, beta)
    w = (resid / (1 - h)[:, None]) ** 2                # HC3 weights
    var0 = np.einsum("n,...ns->...s", A[0] ** 2, w)    # row 0 = intercept
    se = np.sqrt(var0)
    return beta[..., 0, :], se, beta[..., 0, :] / se


def signflip_intercept_test(Y: np.ndarray, Z: np.ndarray, n_perm: int = N_PERM,
                            seed: int = SEED) -> pd.DataFrame:
    """H0: mean of Y = 0 (per column), adjusting for centred nuisance Z.

    Model: Y = b0 + Z g + e, Z centred, so b0_hat = mean(Y); covariates
    change only the SE. Statistic: HC3 t of b0.
    Permutation (Freedman-Lane with sign flips; Winkler et al., 2014):
    residuals of the reduced model Y ~ Z (no intercept) are sign-flipped,
    added back to Z g_hat, and the full model is refitted. One flip vector
    per subject is shared by all columns (states/windows), so their
    dependence is preserved. Assumes errors symmetric about 0 under H0.
    p_perm = (1 + #{|t*| >= |t_obs|}) / (n_perm + 1).
    Also returns p_fwer_maxT (max |t| over the columns of Y).
    """
    Y = np.asarray(Y, float)
    n = Y.shape[0]
    X = np.column_stack([np.ones(n), Z])
    est, se, t_obs = _hc3_intercept_t(X, Y)
    if Z.shape[1]:
        gamma = np.linalg.lstsq(Z, Y, rcond=None)[0]
        fitted, resid = Z @ gamma, Y - Z @ gamma
    else:
        fitted, resid = np.zeros_like(Y), Y
    rng = np.random.default_rng(seed)
    t_perm = np.empty((n_perm, Y.shape[1]))
    for start in range(0, n_perm, 1000):               # chunks keep memory small
        flips = rng.choice([-1.0, 1.0], size=(min(1000, n_perm - start), n))
        Ystar = fitted[None] + flips[:, :, None] * resid[None]
        t_perm[start:start + len(flips)] = _hc3_intercept_t(X, Ystar)[2]
    abs_obs, abs_perm = np.abs(t_obs), np.abs(t_perm)
    p_perm = (1 + (abs_perm >= abs_obs).sum(axis=0)) / (n_perm + 1)
    max_t = abs_perm.max(axis=1)
    p_maxT = (1 + (max_t[:, None] >= abs_obs[None]).sum(axis=0)) / (n_perm + 1)
    z = sps.norm.ppf(0.975)
    return pd.DataFrame({"estimate": est, "se": se, "ci_low": est - z * se,
                         "ci_high": est + z * se, "t": t_obs,
                         "p_raw": 2 * sps.norm.sf(abs_obs),
                         "p_permutation": p_perm, "p_fwer_maxT": p_maxT})


# ------------------------------------------------------------------ condition data
CONDITIONS = ["Congruent", "Incongruent"]
WINDOWS = ["analysis", "n2", "theta"]
WINDOW_LABELS = {"analysis": "Analysis (−200–800 ms)", "n2": "N2 (200–350 ms)",
                 "theta": "Theta (400–750 ms)"}
FIXED_SAMPLE_FILE = "p2_4_fixed_subjects.csv"


def load_condition_coverage() -> pd.DataFrame:
    """condition_metrics.csv -> one row per subject, columns cm_<cond>_<win>_<S> in pp.

    Uses `coverage` (share of labeled samples; A-E sum to 1 per cell), x100.
    """
    m = read_data("condition_metrics.csv", COND_DATA_DIR)
    unknown = sorted(set(m["state"]) - set(STATES))
    if unknown:   # guard: never silently drop a state (wrong --dataset)
        raise ValueError(f"condition_metrics has states {unknown} not in {STATES}; "
                         f"check --dataset (now {DATASET})")
    m = m[m["condition"].isin(CONDITIONS) & m["window"].isin(WINDOWS)]
    keys = ["subject_id", "condition", "window"]
    if m.duplicated(keys + ["state"]).any():
        raise ValueError("Duplicate subject/condition/window/state rows")
    if not m.groupby(keys).size().eq(len(STATES)).all():
        raise ValueError("Some subject/condition/window cells lack a state")
    sums = m.groupby(keys)["coverage"].sum()
    if (sums.sub(1).abs() > SUM_TOL).any():
        raise ValueError("Coverage does not sum to 1 in some cells")
    print(f"condition_metrics: {m['subject_id'].nunique()} subjects; coverage sums "
          f"{sums.min():.12f}-{sums.max():.12f}; zero cells: "
          f"{m.loc[m['coverage'] <= 0, keys + ['state']].values.tolist()}")
    wide = m.pivot_table(index="subject_id", columns=["condition", "window", "state"],
                         values="coverage") * 100
    wide.columns = [f"cm_{c}_{w}_{s}" for c, w, s in wide.columns]
    if wide.isna().any().any():
        raise ValueError("Missing condition cells after pivot")
    return wide.reset_index()


def build_condition_sample():
    """Fixed sample (N=136) for condition analyses, with a rule-based check.

    Rule: in condition_metrics, Simon QC pass, valid covariates. The rule
    sample must equal p2_4_fixed_subjects.csv; the fixed list is used.
    Returns (frame with cm_* columns and covariates, sample log).
    """
    subjects = load_subjects()
    cm = load_condition_coverage()
    fixed = read_data(FIXED_SAMPLE_FILE)[["subject_id", "group", "age", "gender"]]
    e = subjects.copy()
    e["group_valid"] = e["group"].isin(GROUPS)
    e["simon_recorded"] = e["trials_simon"].notna()
    e["simon_qc_pass"] = e["trials_simon"].isin(SIMON_QC_PASS)
    e["in_condition_metrics"] = e["subject_id"].isin(cm["subject_id"])
    e["covariates_valid"] = e["gender"].isin(VALID_SEX) & e["age"].notna()
    rules = [("group_valid", "group not PD/Control"),
             ("simon_recorded", "no Simon recording (trials_simon missing)"),
             ("simon_qc_pass", "Simon QC fail (trials_simon = exclude)"),
             ("in_condition_metrics", "not in condition_metrics (trial/segmentation QC)"),
             ("covariates_valid", "invalid covariate")]
    log = sample_log(e, "condition_fixed", rules)
    rule_ids = set(log.loc[log["included"], "subject_id"])
    fixed_ids = set(fixed["subject_id"])
    if rule_ids != fixed_ids:
        raise ValueError(f"Rule sample != fixed sample: only rule {sorted(rule_ids - fixed_ids)}, "
                         f"only fixed {sorted(fixed_ids - rule_ids)}")
    chk = fixed.merge(subjects, on="subject_id", suffixes=("", "_s"))
    if not (chk["group"].eq(chk["group_s"]) & chk["age"].eq(chk["age_s"])
            & chk["gender"].eq(chk["gender_s"])).all():
        raise ValueError("Fixed sample covariates differ from subjects.csv")
    frame = subjects[subjects["subject_id"].isin(fixed_ids)].merge(
        cm, on="subject_id", validate="one_to_one")
    print(f"\n[condition_fixed] N = {len(frame)} "
          f"({frame['group'].value_counts().reindex(GROUPS).to_dict()}); "
          f"identical to {FIXED_SAMPLE_FILE}")
    for r in log[~log["included"]].itertuples():
        print(f"   excluded {r.subject_id} ({r.group}): {r.reason}")
    print(frame.groupby("group").agg(
        age_mean=("age", "mean"), age_sd=("age", "std"),
        n_F=("gender", lambda g: int((g == "F").sum()))).round(1).to_string())
    return frame, log


# ------------------------------------------------------------------ between-group permutation
def _hc3_coef_t(X: np.ndarray, Y: np.ndarray, idx: int):
    """Coefficient `idx`, HC3 SE and t for Y (..., n, S) on fixed X (n, p)."""
    XtX_inv = np.linalg.inv(X.T @ X)
    A = XtX_inv @ X.T
    h = np.einsum("ij,ji->i", X, A)
    beta = np.einsum("pn,...ns->...ps", A, Y)
    resid = Y - np.einsum("np,...ps->...ns", X, beta)
    w = (resid / (1 - h)[:, None]) ** 2
    se = np.sqrt(np.einsum("n,...ns->...s", A[idx] ** 2, w))
    return beta[..., idx, :], se, beta[..., idx, :] / se


def freedman_lane_group_test(frame: pd.DataFrame, Y: np.ndarray, n_perm: int = N_PERM,
                             seed: int = SEED) -> pd.DataFrame:
    """PD - Control effect on each column of Y, adjusted for age and sex.

    Full model   Y = b0 + b1*PD + b2*age + b3*male + e   (statistic: HC3 t of b1)
    Reduced model Y = b0 + b2*age + b3*male.
    Freedman-Lane: reduced-model residuals are permuted across subjects and
    added back to the reduced fit; the full model is refitted. The SAME row
    permutation is applied to every column of Y (all states/windows), so
    their dependence is preserved, which also makes max-T valid.
    p_perm = (1 + #{|t*| >= |t_obs|}) / (n_perm + 1); p_fwer_maxT from the
    permutation distribution of max_j |t*_j| over all columns.
    """
    Y = np.asarray(Y, float)
    n = len(frame)
    pd_ = frame["group"].eq("PD").to_numpy(float)
    age = frame["age"].to_numpy(float)
    male = frame["gender"].eq("M").to_numpy(float)
    X = np.column_stack([np.ones(n), pd_, age, male])
    Z = np.column_stack([np.ones(n), age, male])
    est, se, t_obs = _hc3_coef_t(X, Y, 1)
    gamma = np.linalg.lstsq(Z, Y, rcond=None)[0]
    fitted, resid = Z @ gamma, Y - Z @ gamma
    rng = np.random.default_rng(seed)
    t_perm = np.empty((n_perm, Y.shape[1]))
    for start in range(0, n_perm, 500):
        k = min(500, n_perm - start)
        perms = np.argsort(rng.random((k, n)), axis=1)
        Ystar = fitted[None] + resid[perms]
        t_perm[start:start + k] = _hc3_coef_t(X, Ystar, 1)[2]
    abs_obs, abs_perm = np.abs(t_obs), np.abs(t_perm)
    p_perm = (1 + (abs_perm >= abs_obs).sum(axis=0)) / (n_perm + 1)
    max_t = abs_perm.max(axis=1)
    p_maxT = (1 + (max_t[:, None] >= abs_obs[None]).sum(axis=0)) / (n_perm + 1)
    return pd.DataFrame({"estimate_fl": est, "t": t_obs, "p_permutation": p_perm,
                         "p_fwer": p_maxT})
