"""P4a.2: generalization statistics, one BH-FDR family of 10 tests per task.

config.yaml -> phase4.generalization.tests_per_task:
  tests 1-5  Task - Rest coverage change for A-E, subjects passing both the task and Rest
             rules (after K5 recording QC); sign-flip test of the MEAN change (10000 sign
             flips, random_seed); mean with 95% bootstrap CI (2000 resamples, random_seed,
             as config statistics.effect_sizes); median saved as a descriptive column
  tests 6-10 PD - control task coverage for A-E: OLS coverage ~ group + age + sex, HC3
             standard errors (sex-complete sample); coefficient, HC3 95% CI and HC3 p
  FDR        Benjamini-Hochberg over the 10 tests, one family per task
Oddball and IntervalTiming are the families. Simon is computed with the same code as a
reference column for the figure (family = "reference", not a new family).
Demographics are joined from subjects.csv in memory only.

Writes results/features/p4a_generalization.csv, results/figures/chuong_p4a_generalization.png
Run from the repo root:  python scripts/p4a_stats.py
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
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests

from src import io as pio

cfg = pio.load_config()
SEED = cfg["random_seed"]
N_FLIPS, N_BOOT = 10000, 2000
STATES = list("ABCDE")
FEAT = REPO / "results" / "features"

micro = pd.read_csv(FEAT / "microstates_task.csv").set_index("subject_id")
cov = {
    "Simon": micro[[f"simon_cov_{s}" for s in STATES]].set_axis(STATES, axis=1),
    "Oddball": pd.read_csv(FEAT / "microstates_oddball.csv").set_index("subject_id")[
        [f"oddball_cov_{s}" for s in STATES]].set_axis(STATES, axis=1),
    "IntervalTiming": pd.read_csv(FEAT / "microstates_timing.csv").set_index("subject_id")[
        [f"timing_cov_{s}" for s in STATES]].set_axis(STATES, axis=1),
}
rest = micro[[f"rest_cov_{s}" for s in STATES]].set_axis(STATES, axis=1).dropna()
subj = pio.load_subjects(cfg).set_index("subject_id")
demo = pd.DataFrame({"group": subj["group"].map({"PD": 1, "Control": 0}),
                     "age": subj["age"].astype(float),
                     "sex": subj["gender"].map({"M": 1, "F": 0})})   # 'F|M' -> NaN


def sign_flip_mean(d, signs):
    """Two-sided sign-flip p for the mean of paired differences ``d``."""
    obs = abs(d.mean())
    # element-wise sum rather than ``signs @ d``: same values (checked, < 1e-16), but
    # avoids spurious overflow warnings from macOS Accelerate BLAS in numpy 2.x
    null = np.abs((signs * d[None, :]).sum(axis=1)) / len(d)
    return (np.sum(null >= obs - 1e-12) + 1) / (len(null) + 1)


def boot_ci_mean(d, rng):
    idx = rng.integers(0, len(d), (N_BOOT, len(d)))
    return np.percentile(d[idx].mean(axis=1), [2.5, 97.5])


rows = []
for task, tcov in cov.items():
    family = "reference" if task == "Simon" else task
    tcov = tcov.dropna()
    # ---- tests 1-5: Task - Rest -------------------------------------------
    ids = sorted(set(tcov.index) & set(rest.index))
    diff = tcov.loc[ids] - rest.loc[ids]
    rng = np.random.default_rng(SEED)
    signs = rng.choice([-1.0, 1.0], size=(N_FLIPS, len(ids)))
    for s in STATES:
        d = diff[s].to_numpy()
        lo, hi = boot_ci_mean(d, np.random.default_rng(SEED))
        rows.append({"task": task, "family": family, "test": "task_minus_rest", "state": s,
                     "n": len(d), "n_pd": int(demo.loc[ids, "group"].sum()),
                     "n_control": int((demo.loc[ids, "group"] == 0).sum()),
                     "estimate": d.mean(), "ci_low": lo, "ci_high": hi,
                     "estimate_type": "mean change (points)", "median": float(np.median(d)),
                     "p": sign_flip_mean(d, signs), "p_method": f"sign-flip, {N_FLIPS} flips"})
    # ---- tests 6-10: PD - control in task coverage --------------------------
    g = tcov.join(demo, how="inner").dropna(subset=["group", "age", "sex"])
    for s in STATES:
        fit = smf.ols(f"{s} ~ group + age + sex", data=g).fit(cov_type="HC3")
        lo, hi = fit.conf_int().loc["group"]
        rows.append({"task": task, "family": family, "test": "pd_minus_control", "state": s,
                     "n": int(fit.nobs), "n_pd": int(g.group.sum()), "n_control": int((g.group == 0).sum()),
                     "estimate": fit.params["group"], "ci_low": lo, "ci_high": hi,
                     "estimate_type": "OLS coefficient, PD - control (points), age + sex",
                     "median": np.nan, "p": fit.pvalues["group"], "p_method": "OLS HC3"})

out = pd.DataFrame(rows)
out["q"] = np.nan
for task in cov:
    m = out.task == task
    out.loc[m, "q"] = multipletests(out.loc[m, "p"], method="fdr_bh")[1]
out.to_csv(FEAT / "p4a_generalization.csv", index=False)

pd.set_option("display.width", 200)
show = out.assign(ci=out.apply(lambda r: f"[{r.ci_low:+.2f}, {r.ci_high:+.2f}]", axis=1))
print(show[["task", "test", "state", "n", "estimate", "ci", "median", "p", "q"]].round(4).to_string(index=False))

# ---- figure -------------------------------------------------------------------
COLORS = {"Simon": "#257de0", "Oddball": "#f47230", "IntervalTiming": "#00b894"}
MARKERS = {"Simon": "o", "Oddball": "s", "IntervalTiming": "D"}
LABEL = {"Simon": "Simon (reference)", "Oddball": "Oddball", "IntervalTiming": "Interval Timing"}
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=False)
titles = {"task_minus_rest": "Task − Rest coverage (mean change, 95% bootstrap CI)",
          "pd_minus_control": "PD − control task coverage (age, sex; HC3 95% CI)"}
for ax, test in zip(axes, titles):
    x = np.arange(len(STATES))
    for i, task in enumerate(cov):
        d = out[(out.task == task) & (out.test == test)].set_index("state").loc[STATES]
        xs = x + (i - 1) * 0.22
        ax.errorbar(xs, d.estimate, yerr=[d.estimate - d.ci_low, d.ci_high - d.estimate], fmt="none",
                    ecolor=COLORS[task], elinewidth=2, capsize=0)
        filled = d.q < 0.05
        ax.scatter(xs[filled], d.estimate[filled], marker=MARKERS[task], s=55, color=COLORS[task],
                   edgecolor="white", linewidth=1.5, zorder=3)
        ax.scatter(xs[~filled], d.estimate[~filled], marker=MARKERS[task], s=55, facecolor="white",
                   edgecolor=COLORS[task], linewidth=1.8, zorder=3)
        ax.scatter([], [], marker=MARKERS[task], s=55, color=COLORS[task], label=LABEL[task])
    ax.axhline(0, color=INK2, lw=1)
    ax.set_xticks(x, STATES, color=INK)
    ax.set_xlabel("Microstate", color=INK)
    ax.set_ylabel("Coverage difference (percentage points)", color=INK)
    ax.set_title(titles[test], fontsize=10.5, color=INK, loc="left")
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.tick_params(colors=INK2)
axes[0].scatter([], [], marker="o", s=55, facecolor="white", edgecolor=INK2, label="open = q ≥ 0.05")
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, frameon=False, fontsize=9, loc="upper center", ncol=4,
           bbox_to_anchor=(0.5, 1.0))
fig.text(0.01, 0.005, "Filled: BH-FDR q < 0.05 within the task's family of 10 tests (Simon: reference, same code). "
         "Ns in results/features/p4a_generalization.csv.", fontsize=7.5, color=INK2)
fig.tight_layout(rect=(0, 0.03, 1, 0.93))
fig.savefig(REPO / "results" / "figures" / "chuong_p4a_generalization.png", dpi=200)
