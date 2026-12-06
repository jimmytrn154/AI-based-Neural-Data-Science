"""Analysis 2. Simon state probability (coverage): PD vs Control.

Run from the project folder (Windows / VS Code terminal):
    python src/overall_analysis/02_simon_group_comparison.py              (K5)
    python src/overall_analysis/02_simon_group_comparison.py --dataset K4 (K4 with Central)

Question: does whole-task Simon coverage of each state A-E differ between
PD and Control?
Model (per state): cov_simon ~ group + age + sex, OLS with HC3 SE
          (stats.group_linear_model). Coefficient = PD - Control, adjusted,
          in percentage points (pp).
FDR: Benjamini-Hochberg over the K states (K5: 5, K4: 4), separately within each sample.

Samples
    primary     : Simon QC pass (trials_simon ok/partial), valid Simon
                  coverage, valid group and covariates.
    matched_rest: additionally valid Rest coverage (= Analysis 1 matched
                  sample = Analysis 3 sample), so Rest and Simon group
                  differences can be compared on identical subjects.

Inputs : data/subjects.csv, data/microstates_task.csv (K4: data/K4/microstates_task_K4.csv)
Outputs: results/overall_analysis/02_simon_group_comparison.csv
         results/overall_analysis/02_simon_sample_log.csv
         figures/overall_analysis/02_simon_group_comparison.png
"""
import oa_common as oc

ANALYSIS = "02_simon_group_comparison"
SAMPLES = {"primary": "simon_qc", "matched_rest": "rest_simon_paired"}
LABELS = {"primary": "Primary (Simon QC)", "matched_rest": "Matched to Rest sample"}


def main():
    oc.configure_from_cli(allowed=("K5", "K4"))
    _, logs, frames = oc.build_samples(SAMPLES)
    logs.to_csv(oc.RESULTS_DIR / "02_simon_sample_log.csv", index=False)

    rows = []
    for name in SAMPLES:
        rows += oc.group_ols_rows(frames[name], "simon", ANALYSIS, name)
    table = oc.fdr_table(rows)
    for name, block in table.groupby("sample"):
        print(f"Sum of {len(oc.STATES)} estimates [{name}]: {block['estimate'].sum():.2e}")
    table.to_csv(oc.RESULTS_DIR / f"{ANALYSIS}.csv", index=False)

    show = ["sample", "state", "n_PD", "n_Control", "mean_PD", "mean_Control",
            "estimate", "ci_low", "ci_high", "p_raw", "p_fdr", "significant"]
    print("\n" + table[show].round(4).to_string(index=False))
    oc.plot_group_comparison(table, frames["primary"], "simon", LABELS,
                             "Analysis 2. Simon state coverage: PD vs Control" + oc.title_suffix(),
                             f"{ANALYSIS}.png", xlim=oc.FOREST_XLIM)
    print(f"\nSaved: {oc.RESULTS_DIR.relative_to(oc.ROOT)}/{ANALYSIS}.csv, 02_simon_sample_log.csv; "
          f"{oc.FIGURES_DIR.relative_to(oc.ROOT)}/{ANALYSIS}.png")


if __name__ == "__main__":
    main()
