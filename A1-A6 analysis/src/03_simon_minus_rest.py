"""Analysis 3. Within-group Simon - Rest change in state probability (coverage).

Run from the project folder (Windows / VS Code terminal):
    python src/overall_analysis/03_simon_minus_rest.py              (K5)
    python src/overall_analysis/03_simon_minus_rest.py --dataset K4 (K4 with Central)

Metric: dP_i(S) = cov_simon_i(S) - cov_rest_i(S)   [pp]; sum over S of dP = 0.

Part 1 - within-group (PD and Control separately)
    H0: E[dP(S)] = 0. Model dP = b0 + g1*age_c + g2*male_c + e, covariates
    centred within the group, so b0_hat = group mean dP (adjustment only
    changes the SE). HC3 t of b0 is the test statistic.
    p_raw: normal approximation of HC3 t.
    p_permutation: sign-flip (Freedman-Lane), 10,000 flips, one flip vector
    per subject shared by all states (oa_common.signflip_intercept_test).
    FDR family: 2 groups x K states (K5: 10, K4: 8 tests). PRIMARY = BH on p_permutation
    (column p_permutation_fdr); p_fdr = BH on p_raw is reported as a check.
Part 2 - between-group
    dP ~ group + age + sex, OLS HC3 (stats.group_linear_model), PD - Control.
    FDR family: K states. Same model as B2 'rq1_group_delta' coverage rows (K5)
    (identical sample); only the FDR family differs (B2: 4 metrics x 5 states).

Sample: valid Rest and Simon coverage, Simon QC pass, valid covariates
        (= 'rest_simon_paired', identical to the matched samples of Analyses 1-2).

Inputs : data/subjects.csv, data/microstates_task.csv (K4: data/K4/microstates_task_K4.csv)
Outputs: results/overall_analysis/03_simon_minus_rest.csv
         results/overall_analysis/03_simon_minus_rest_sample_log.csv
         figures/overall_analysis/03_simon_minus_rest.png
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.stats.multitest import multipletests

import oa_common as oc

ANALYSIS = "03_simon_minus_rest"
SAMPLE = "rest_simon_paired"
CONTRAST_W = "Simon - Rest (within-group mean dP; age/sex centred)"


def within_rows(frame):
    rows = []
    for g_i, grp in enumerate(oc.GROUPS):
        sub = frame[frame["group"].eq(grp)]
        Y = sub[[f"delta_cov_{s}" for s in oc.STATES]].to_numpy(float)
        res = oc.signflip_intercept_test(Y, oc.centered_covariates(sub),
                                         seed=oc.SEED + g_i)
        for j, state in enumerate(oc.STATES):
            rows.append({
                "analysis": ANALYSIS, "sample": SAMPLE,
                "family": f"{ANALYSIS}|within_group", "task": "simon - rest",
                "state": state, "group": grp, "contrast": CONTRAST_W,
                "unit": "pp (coverage, %)",
                "model": "dP ~ 1 + age_c + sex_c (HC3); sign-flip Freedman-Lane",
                f"n_{grp}": len(sub),
                "mean_rest": sub[f"rest_cov_{state}"].mean(),
                "mean_simon": sub[f"simon_cov_{state}"].mean(),
                "sd_delta": sub[f"delta_cov_{state}"].std(),
                **res.iloc[j][["estimate", "se", "ci_low", "ci_high", "t",
                               "p_raw", "p_permutation"]].to_dict()})
    table = pd.DataFrame(rows)
    table["p_fdr"] = multipletests(table["p_raw"], method="fdr_bh")[1]
    table["p_permutation_fdr"] = multipletests(table["p_permutation"], method="fdr_bh")[1]
    return oc.finalize(table, sig_col="p_permutation_fdr")


def main():
    oc.configure_from_cli(allowed=("K5", "K4"))
    data, logs, frames = oc.build_samples({SAMPLE: SAMPLE})
    logs.to_csv(oc.RESULTS_DIR / f"{ANALYSIS}_sample_log.csv", index=False)
    frame = frames[SAMPLE]
    for s in oc.STATES:
        frame[f"delta_cov_{s}"] = frame[f"simon_cov_{s}"] - frame[f"rest_cov_{s}"]
    print("max |sum of dP over states|:",
          frame[[f"delta_cov_{s}" for s in oc.STATES]].sum(axis=1).abs().max())

    within = within_rows(frame)
    between = oc.fdr_table(oc.group_ols_rows(
        frame, "simon - rest", ANALYSIS, SAMPLE, family=f"{ANALYSIS}|between_group",
        col_fmt="delta_cov_{state}", outcome="dP"))
    between["contrast"] = "PD - Control of (Simon - Rest), adjusted for age, sex"
    table = pd.concat([within, between], ignore_index=True)
    table.to_csv(oc.RESULTS_DIR / f"{ANALYSIS}.csv", index=False)

    pd.set_option("display.width", 200)
    print(f"\nWithin-group (primary: p_permutation_fdr, family = {2 * len(oc.STATES)})")
    print(within[["group", "state", "n_PD", "n_Control", "mean_rest", "mean_simon",
                  "estimate", "ci_low", "ci_high", "p_raw", "p_permutation",
                  "p_permutation_fdr", "p_fdr"]].round(4).to_string(index=False))
    print("\nBetween-group on dP (p_fdr, family = 5)")
    print(between[["state", "n_PD", "n_Control", "mean_PD", "mean_Control", "estimate",
                   "ci_low", "ci_high", "p_raw", "p_fdr"]].round(4).to_string(index=False))
    plot(within, between)
    print(f"\nSaved: {oc.RESULTS_DIR.relative_to(oc.ROOT)}/{ANALYSIS}.csv, {ANALYSIS}_sample_log.csv; "
          f"{oc.FIGURES_DIR.relative_to(oc.ROOT)}/{ANALYSIS}.png")


def plot(within, between):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    y = np.arange(len(oc.STATES))[::-1]
    for g_i, grp in enumerate(oc.GROUPS):
        b = within[within["group"].eq(grp)].set_index("state").loc[oc.STATES]
        yy = y + (0.15 if g_i == 0 else -0.15)
        n = int(b[f"n_{grp}"].iloc[0])
        ax1.errorbar(b["estimate"], yy, xerr=[b["estimate"] - b["ci_low"],
                     b["ci_high"] - b["estimate"]], fmt="o", color=oc.COLORS[grp],
                     capsize=3, label=f"{grp} (n={n})")
        for k, s in enumerate(oc.STATES):
            mark = oc.stars(b.loc[s, "p_permutation_fdr"])
            if mark:
                ax1.text(b.loc[s, "ci_high"] + 0.2, yy[k], mark, va="center",
                         color=oc.COLORS[grp])
    ax1.set_title("Within group: Simon − Rest, 95% CI (HC3)")
    ax1.set_xlabel("ΔP = Simon − Rest (pp)")
    ax1.legend(frameon=False, fontsize=8, loc="lower right")

    b = between.set_index("state").loc[oc.STATES]
    ax2.errorbar(b["estimate"], y, xerr=[b["estimate"] - b["ci_low"],
                 b["ci_high"] - b["estimate"]], fmt="o", color="black", capsize=3,
                 label=f"N={int(b['n_PD'].iloc[0] + b['n_Control'].iloc[0])}")
    for k, s in enumerate(oc.STATES):
        if oc.stars(b.loc[s, "p_fdr"]):
            ax2.text(b.loc[s, "ci_high"] + 0.2, y[k], oc.stars(b.loc[s, "p_fdr"]),
                     va="center")
    ax2.set_title("Between group: PD − Control of ΔP, 95% CI (HC3)")
    ax2.set_xlabel("PD − Control (pp), adjusted for age and sex")
    ax2.legend(frameon=False, fontsize=8, loc="lower right")
    for ax in (ax1, ax2):
        ax.axvline(0, color="black", lw=0.8)
        ax.set_xlim(oc.FOREST_XLIM)
    ax1.set_yticks(y, oc.STATES)
    fig.text(0.5, -0.03, f"Left: sign-flip permutation p, BH-FDR over 2 groups × {len(oc.STATES)} states. "
             f"Right: BH-FDR over {len(oc.STATES)} states.  * p<.05, ** p<.01, *** p<.001.",
             ha="center", fontsize=8)
    fig.suptitle("Analysis 3. Rest → Simon change in state coverage" + oc.title_suffix(), fontsize=12)
    fig.tight_layout()
    oc.save_fig(fig, f"{ANALYSIS}.png")


if __name__ == "__main__":
    main()
