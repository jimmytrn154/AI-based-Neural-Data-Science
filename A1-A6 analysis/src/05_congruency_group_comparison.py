"""Analysis 5. Congruency effect dP = Incongruent - Congruent: PD vs Control.

Run from the project folder (Windows / VS Code terminal):
    python src/overall_analysis/05_congruency_group_comparison.py              (K5)
    python src/overall_analysis/05_congruency_group_comparison.py --dataset K4 (K4 with Central)
    python src/overall_analysis/05_congruency_group_comparison.py --dataset K4noC (K4 without Central)

Metric: dP_i(w, S) = cov_Inc_i(w, S) - cov_Con_i(w, S)   [pp]; sum_S dP = 0.
Model (per window x state): dP ~ group + age + sex, OLS HC3
          (stats.group_linear_model). Coefficient = PD - Control, pp.
Inference
    p_raw / p_fdr : HC3 normal approximation; BH over 3 windows x K states (K5: 15, K4: 12)
                    (primary; `significant` is based on p_fdr).
    p_permutation : Freedman-Lane permutation of reduced-model (age + sex)
                    residuals, HC3 t statistic, 10,000 permutations.
    p_fwer        : max-T over all window x state tests from the same permutations
                    (one row permutation shared by every window/state).
Sample: fixed sample (p2_4_fixed_subjects.csv, N = 136).
Overlap with existing work: B8 tested dC, dE and D = dE - dC in N2/theta in
one FDR family of 6; estimates for dC/dE are the same model and sample,
only the FDR family differs.

Inputs : data/subjects.csv, data/condition_metrics.csv, data/p2_4_fixed_subjects.csv
Outputs: results/overall_analysis/05_congruency_group_comparison.csv
         results/overall_analysis/05_congruency_sample_log.csv
         figures/overall_analysis/05_congruency_group_comparison.png
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import oa_common as oc

ANALYSIS = "05_congruency_group_comparison"
SAMPLE = "condition_fixed"


def add_delta(frame):
    for w in oc.WINDOWS:
        for s in oc.STATES:
            frame[f"delta_{w}_{s}"] = (frame[f"cm_Incongruent_{w}_{s}"]
                                       - frame[f"cm_Congruent_{w}_{s}"])
    sums = max(frame[[f"delta_{w}_{s}" for s in oc.STATES]].sum(axis=1).abs().max()
               for w in oc.WINDOWS)
    print(f"max |sum_S dP| per subject/window: {sums:.1e}")
    return frame


def main():
    oc.configure_from_cli()
    frame, log = oc.build_condition_sample()
    log.to_csv(oc.RESULTS_DIR / "05_congruency_sample_log.csv", index=False)
    frame = add_delta(frame)

    rows = []
    for win in oc.WINDOWS:
        block = oc.group_ols_rows(frame, "simon", ANALYSIS, SAMPLE, family=ANALYSIS,
                                  col_fmt=f"delta_{win}_" + "{state}", outcome="dP")
        for r in block:
            r.update(condition="Incongruent - Congruent", window=win,
                     contrast="PD - Control of (Inc - Con), adjusted for age, sex")
        rows += block
    table = oc.fdr_table(rows)

    cols = [f"delta_{w}_{s}" for w in oc.WINDOWS for s in oc.STATES]
    perm = oc.freedman_lane_group_test(frame, frame[cols].to_numpy(float))
    if not np.allclose(perm["estimate_fl"], table["estimate"]):
        raise RuntimeError("Permutation and OLS estimates disagree (row order?)")
    table["t"] = perm["t"].to_numpy()
    table["p_permutation"] = perm["p_permutation"].to_numpy()
    table["p_fwer"] = perm["p_fwer"].to_numpy()
    table.to_csv(oc.RESULTS_DIR / f"{ANALYSIS}.csv", index=False)

    pd.set_option("display.width", 200)
    show = ["window", "state", "mean_PD", "mean_Control", "estimate", "ci_low",
            "ci_high", "p_raw", "p_fdr", "p_permutation", "p_fwer", "significant"]
    print("\n" + table[show].round(4).to_string(index=False))
    plot(table, len(frame))
    print(f"\nSaved: {oc.RESULTS_DIR.relative_to(oc.ROOT)}/{ANALYSIS}.csv, 05_congruency_sample_log.csv; "
          f"{oc.FIGURES_DIR.relative_to(oc.ROOT)}/{ANALYSIS}.png")


def plot(table, n):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4), sharey=True)
    y = np.arange(len(oc.STATES))[::-1]
    for ax, win in zip(axes, oc.WINDOWS):
        b = table[table["window"].eq(win)].set_index("state").loc[oc.STATES]
        ax.errorbar(b["estimate"], y, xerr=[b["estimate"] - b["ci_low"],
                    b["ci_high"] - b["estimate"]], fmt="o", color="black", capsize=3)
        for k, s in enumerate(oc.STATES):
            mark = oc.stars(b.loc[s, "p_fdr"]) + ("†" if b.loc[s, "p_fwer"] < oc.ALPHA else "")
            if mark:
                ax.text(b.loc[s, "ci_high"] + 0.3, y[k], mark, va="center")
        ax.axvline(0, color="black", lw=0.8)
        ax.set_xlim(oc.COND_DELTA_XLIM)
        ax.set_title(oc.WINDOW_LABELS[win])
        ax.set_xlabel("PD − Control of ΔP (pp)")
    axes[0].set_yticks(y, oc.STATES)
    fig.text(0.5, -0.04, f"ΔP = Incongruent − Congruent; OLS HC3 adjusted for age and sex; "
             f"N = {n} (fixed sample). * BH-FDR over {3 * len(oc.STATES)} tests (* p<.05, ** p<.01, "
             "*** p<.001); † max-T FWER p<.05 (Freedman–Lane, 10,000 permutations).",
             ha="center", fontsize=8)
    fig.suptitle("Analysis 5. Congruency effect on state coverage: PD vs Control" + oc.title_suffix(), fontsize=12)
    fig.tight_layout()
    oc.save_fig(fig, f"{ANALYSIS}.png")


if __name__ == "__main__":
    main()
