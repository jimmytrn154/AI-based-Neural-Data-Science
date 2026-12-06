"""Analysis 4. Congruent / Incongruent state probability: PD vs Control.

Run from the project folder (Windows / VS Code terminal):
    python src/overall_analysis/04_condition_group_comparison.py              (K5)
    python src/overall_analysis/04_condition_group_comparison.py --dataset K4 (K4 with Central)
    python src/overall_analysis/04_condition_group_comparison.py --dataset K4noC (K4 without Central)

Question: within each condition, does state coverage differ between groups?
Model (per condition x window x state): cov ~ group + age + sex, OLS HC3
          (stats.group_linear_model). Coefficient = PD - Control, adjusted, pp.
FDR: BH within each condition over 3 windows x K states (K5: 15, K4: 12 tests).
Windows (condition_metrics.csv): analysis = -200..800 ms (whole epoch,
          includes the pre-stimulus baseline), n2 = 200-350 ms,
          theta = 400-750 ms.
Sample: fixed sample (p2_4_fixed_subjects.csv, N = 136); the script checks
        that it equals the rule-based sample (condition_metrics + Simon QC +
        valid covariates).
Direction consistency of Con vs Inc estimates is descriptive only; a formal
test of the condition difference between groups is Analysis 5.

Inputs : data/subjects.csv, data/condition_metrics.csv, data/p2_4_fixed_subjects.csv
Outputs: results/overall_analysis/04_condition_group_comparison.csv
         results/overall_analysis/04_condition_sample_log.csv
         figures/overall_analysis/04_condition_group_comparison.png
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import oa_common as oc

ANALYSIS = "04_condition_group_comparison"
SAMPLE = "condition_fixed"


def main():
    oc.configure_from_cli()
    frame, log = oc.build_condition_sample()
    log.to_csv(oc.RESULTS_DIR / "04_condition_sample_log.csv", index=False)

    rows = []
    for cond in oc.CONDITIONS:
        for win in oc.WINDOWS:
            block = oc.group_ols_rows(frame, "simon", ANALYSIS, SAMPLE,
                                      family=f"{ANALYSIS}|{cond}",
                                      col_fmt=f"cm_{cond}_{win}_" + "{state}")
            for r in block:
                r.update(condition=cond, window=win)
            rows += block
    table = oc.fdr_table(rows)
    sums = table.groupby(["condition", "window"])["estimate"].sum().abs().max()
    print(f"max |sum of {len(oc.STATES)} estimates| per condition/window: {sums:.1e}")
    table.to_csv(oc.RESULTS_DIR / f"{ANALYSIS}.csv", index=False)

    pd.set_option("display.width", 200)
    show = ["condition", "window", "state", "mean_PD", "mean_Control", "estimate",
            "ci_low", "ci_high", "p_raw", "p_fdr", "significant"]
    print("\n" + table[show].round(4).to_string(index=False))

    # Descriptive direction consistency between conditions (not a test)
    wide = table.pivot_table(index=["window", "state"], columns="condition",
                             values="estimate")
    same = np.sign(wide["Congruent"]).eq(np.sign(wide["Incongruent"]))
    print(f"\nSame sign Con vs Inc: {int(same.sum())}/{len(same)}; "
          f"r(Con, Inc estimates) = {wide.corr().iloc[0, 1]:.3f}")
    print(wide.assign(same_sign=same).round(3).to_string())

    plot(table, frame)
    print(f"\nSaved: {oc.RESULTS_DIR.relative_to(oc.ROOT)}/{ANALYSIS}.csv, 04_condition_sample_log.csv; "
          f"{oc.FIGURES_DIR.relative_to(oc.ROOT)}/{ANALYSIS}.png")


def plot(table, frame):
    fig, axes = plt.subplots(3, 3, figsize=(13, 10.5),
                             gridspec_kw={"width_ratios": [1, 1, 1.1]})
    x = np.arange(len(oc.STATES))
    y = x[::-1]
    for r, win in enumerate(oc.WINDOWS):
        for c, cond in enumerate(oc.CONDITIONS):
            ax = axes[r, c]
            for i, grp in enumerate(oc.GROUPS):
                sub = frame[frame["group"].eq(grp)]
                m, lo, hi = map(np.array, zip(*[
                    oc.mean_ci(sub[f"cm_{cond}_{win}_{s}"]) for s in oc.STATES]))
                ax.errorbar(x + (i - 0.5) * 0.25, m, yerr=[m - lo, hi - m], fmt="o",
                            color=oc.COLORS[grp], capsize=3, ms=4,
                            label=f"{grp} (n={len(sub)})")
            ax.set_xticks(x, oc.STATES)
            ax.set_ylim(oc.COND_COVERAGE_YLIM)
            ax.set_ylabel(f"{oc.WINDOW_LABELS[win]}\ncoverage (%)" if c == 0 else "")
            if r == 0:
                ax.set_title(f"{cond}: group mean ± 95% CI")
                if c == 0:
                    ax.legend(frameon=False, fontsize=8)

        ax = axes[r, 2]
        for j, (cond, mk, fill) in enumerate([("Congruent", "o", "full"),
                                              ("Incongruent", "s", "none")]):
            b = table[table["window"].eq(win) & table["condition"].eq(cond)
                      ].set_index("state").loc[oc.STATES]
            yy = y + (0.15 if j == 0 else -0.15)
            ax.errorbar(b["estimate"], yy, xerr=[b["estimate"] - b["ci_low"],
                        b["ci_high"] - b["estimate"]], fmt=mk, color="black",
                        fillstyle=fill, capsize=3, ms=5, label=cond)
            for k, s in enumerate(oc.STATES):
                if oc.stars(b.loc[s, "p_fdr"]):
                    ax.text(b.loc[s, "ci_high"] + 0.3, yy[k], oc.stars(b.loc[s, "p_fdr"]),
                            va="center")
        ax.axvline(0, color="black", lw=0.8)
        ax.set_xlim(oc.COND_FOREST_XLIM)
        ax.set_yticks(y, oc.STATES)
        if r == 0:
            ax.set_title("PD − Control (adjusted), 95% CI (HC3)")
            ax.legend(frameon=False, fontsize=8, loc="lower right")
        if r == 2:
            ax.set_xlabel("PD − Control (pp)")
    for ax in axes[2, :2]:
        ax.set_xlabel("Microstate")
    fig.text(0.5, -0.01, f"N = {len(frame)} (fixed sample). BH-FDR within each condition "
             f"over 3 windows × {len(oc.STATES)} states: * p<.05, ** p<.01, *** p<.001.",
             ha="center", fontsize=8)
    fig.suptitle("Analysis 4. State coverage by condition: PD vs Control" + oc.title_suffix(), fontsize=12)
    fig.tight_layout()
    oc.save_fig(fig, f"{ANALYSIS}.png")


if __name__ == "__main__":
    main()
