"""Analysis 6. Within-group congruency effect dP = Incongruent - Congruent.

Run from the project folder (Windows / VS Code terminal):
    python src/overall_analysis/06_congruency_within_group.py              (K5)
    python src/overall_analysis/06_congruency_within_group.py --dataset K4 (K4 with Central)
    python src/overall_analysis/06_congruency_within_group.py --dataset K4noC (K4 without Central)

Metric: dP_i(w, S) = cov_Inc_i(w, S) - cov_Con_i(w, S)   [pp]; sum_S dP = 0.
Test (PD and Control separately): H0 E[dP(w, S)] = 0.
    Model dP = b0 + g1*age_c + g2*male_c + e (covariates centred within the
    group, so b0_hat = group mean dP; adjustment changes only the SE).
    Statistic: HC3 t of b0.
    p_raw: normal approximation.  p_permutation: sign-flip Freedman-Lane,
    10,000 flips; one flip vector per subject shared by all 3 windows x 5
    states (oa_common.signflip_intercept_test).
FDR family: 2 groups x 3 windows x K states (K5: 30, K4: 24 tests). PRIMARY = BH on
    p_permutation (p_permutation_fdr); p_fdr = BH on p_raw, as a check.
Extends the earlier C/E-only analysis (B7) to all states. The B7 contrast
    dE - dC is not re-tested here (it is a linear combination of the rows
    below; the E-vs-C relation is examined with log-ratios in Analysis 7).
Sample: fixed sample (p2_4_fixed_subjects.csv, N = 136).

Inputs : data/subjects.csv, data/condition_metrics.csv, data/p2_4_fixed_subjects.csv
Outputs: results/overall_analysis/06_congruency_within_group.csv
         results/overall_analysis/06_congruency_sample_log.csv
         figures/overall_analysis/06_congruency_within_group.png
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.stats.multitest import multipletests

import oa_common as oc

ANALYSIS = "06_congruency_within_group"
SAMPLE = "condition_fixed"


def main():
    oc.configure_from_cli()
    global COLS
    COLS = [(w, s) for w in oc.WINDOWS for s in oc.STATES]
    frame, log = oc.build_condition_sample()
    log.to_csv(oc.RESULTS_DIR / "06_congruency_sample_log.csv", index=False)
    for w, s in COLS:
        frame[f"delta_{w}_{s}"] = frame[f"cm_Incongruent_{w}_{s}"] - frame[f"cm_Congruent_{w}_{s}"]

    rows = []
    for g_i, grp in enumerate(oc.GROUPS):
        sub = frame[frame["group"].eq(grp)]
        Y = sub[[f"delta_{w}_{s}" for w, s in COLS]].to_numpy(float)
        res = oc.signflip_intercept_test(Y, oc.centered_covariates(sub), seed=oc.SEED + g_i)
        for j, (w, s) in enumerate(COLS):
            rows.append({
                "analysis": ANALYSIS, "sample": SAMPLE, "family": ANALYSIS,
                "task": "simon", "condition": "Incongruent - Congruent", "window": w,
                "state": s, "group": grp,
                "contrast": "Inc - Con (within-group mean dP; age/sex centred)",
                "unit": "pp (coverage, %)",
                "model": "dP ~ 1 + age_c + sex_c (HC3); sign-flip Freedman-Lane",
                f"n_{grp}": len(sub),
                "mean_congruent": sub[f"cm_Congruent_{w}_{s}"].mean(),
                "mean_incongruent": sub[f"cm_Incongruent_{w}_{s}"].mean(),
                "sd_delta": sub[f"delta_{w}_{s}"].std(),
                **res.iloc[j][["estimate", "se", "ci_low", "ci_high", "t", "p_raw",
                               "p_permutation"]].to_dict()})
    table = pd.DataFrame(rows)
    table["p_fdr"] = multipletests(table["p_raw"], method="fdr_bh")[1]
    table["p_permutation_fdr"] = multipletests(table["p_permutation"], method="fdr_bh")[1]
    table = oc.finalize(table, sig_col="p_permutation_fdr")
    table.to_csv(oc.RESULTS_DIR / f"{ANALYSIS}.csv", index=False)

    pd.set_option("display.width", 200)
    show = ["group", "window", "state", "estimate", "ci_low", "ci_high", "p_raw",
            "p_permutation", "p_permutation_fdr", "p_fdr", "significant"]
    print("\n" + table[show].round(4).to_string(index=False))
    plot(table)
    print(f"\nSaved: {oc.RESULTS_DIR.relative_to(oc.ROOT)}/{ANALYSIS}.csv, 06_congruency_sample_log.csv; "
          f"{oc.FIGURES_DIR.relative_to(oc.ROOT)}/{ANALYSIS}.png")


def plot(table):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), sharey=True)
    y = np.arange(len(oc.STATES))[::-1]
    for ax, win in zip(axes, oc.WINDOWS):
        for g_i, grp in enumerate(oc.GROUPS):
            b = table[table["window"].eq(win) & table["group"].eq(grp)
                      ].set_index("state").loc[oc.STATES]
            yy = y + (0.15 if g_i == 0 else -0.15)
            ax.errorbar(b["estimate"], yy, xerr=[b["estimate"] - b["ci_low"],
                        b["ci_high"] - b["estimate"]], fmt="o", color=oc.COLORS[grp],
                        capsize=3, label=f"{grp} (n={int(b[f'n_{grp}'].iloc[0])})")
            for k, s in enumerate(oc.STATES):
                mark = oc.stars(b.loc[s, "p_permutation_fdr"])
                if mark:
                    ax.text(b.loc[s, "ci_high"] + 0.2, yy[k], mark, va="center",
                            color=oc.COLORS[grp])
        ax.axvline(0, color="black", lw=0.8)
        ax.set_xlim(oc.COND_DELTA_XLIM)
        ax.set_title(oc.WINDOW_LABELS[win])
        ax.set_xlabel("ΔP = Incongruent − Congruent (pp)")
    axes[0].set_yticks(y, oc.STATES)
    axes[0].legend(frameon=False, fontsize=8, loc="lower left")
    fig.text(0.5, -0.04, "Within-group mean ΔP ± 95% CI (HC3, age/sex centred). "
             f"Sign-flip permutation (10,000), BH-FDR over 2 groups × 3 windows × {len(oc.STATES)} states: "
             "* p<.05, ** p<.01, *** p<.001.", ha="center", fontsize=8)
    fig.suptitle("Analysis 6. Within-group congruency effect on state coverage" + oc.title_suffix(), fontsize=12)
    fig.tight_layout()
    oc.save_fig(fig, f"{ANALYSIS}.png")


if __name__ == "__main__":
    main()
