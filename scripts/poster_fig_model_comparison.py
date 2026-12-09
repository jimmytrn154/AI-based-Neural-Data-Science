"""Poster figure: model comparison with matched inputs (v2), fig_model_comparison_matched.

Separate from scripts/poster_figures.py so that file's uncommitted edits are not touched; it
reuses that module's print style, save() and Checker (every drawn number must appear in the
"## Model comparison (matched inputs, v2)" section of poster/results_summary.md). Writes
poster/figures/print/fig_model_comparison_matched.{pdf,svg,png} (a new name: the existing
fig_model_comparison files are not overwritten).

Per target (MoCA < 26 above, PD vs control below): three panels = input (Rest, Simon,
Rest + Simon), rows = model; dot = pooled repeat-1 AUC with its 95% subject-bootstrap CI, small
bar = mean within-fold AUC; shaded band = the non-EEG baseline (repeat 1, CI), dashed line =
chance. Right: incremental delta AUC (baseline + EEG minus baseline, repeat 1, paired bootstrap
CI) with a zero line. Hollow markers = exploratory; filled = the pre-specified models
(Microstate EEG_LogReg Rest + Simon, EEGNet Simon). Spectral is on the P2.8 QC sample (n = 110)
against the baseline refitted on those 110.

Source: results/exploratory/model_comparison_matched.csv (scripts/model_comparison_matched.py).
Run from the repo root:  .venv/bin/python scripts/poster_fig_model_comparison.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import poster_figures as pf

pf._SECTIONS["mc"] = "## Model comparison (matched inputs, v2)"
F_MC = ROOT / "results" / "exploratory" / "model_comparison_matched.csv"
MODELS = ["Microstate LogReg", "EEGNet", "LaBraM", "Spectral", "Cz delta (Singh 2023)"]
LABEL = {"Microstate LogReg": "Microstate\nLogReg", "EEGNet": "EEGNet", "LaBraM": "LaBraM",
         "Spectral": "Spectral\n(n = 110)", "Cz delta (Singh 2023)": "Cz delta\n(Singh 2023)"}
INPUTS = ["Rest", "Simon", "Rest + Simon"]
TARGETS = [("moca", "MoCA < 26", "M0 (age, sex, group)"), ("diagnosis", "PD vs. control", "age + sex")]
BAND = {"moca": "#E69F00", "diagnosis": "0.55"}
PT = pf.PT


def fig_model_comparison_matched():
    ck = pf.Checker("fig_model_comparison_matched")
    d = pd.read_csv(F_MC)
    r1 = d[d.folds == "repeat 1"]
    fig = plt.figure(figsize=(pf.FULL_W, 44 * pf.CM))
    gs = fig.add_gridspec(2, 4, width_ratios=[1, 1, 1, 1.35], wspace=0.12, hspace=0.42,
                          left=0.12, right=0.865, top=0.895, bottom=0.165)
    ys = np.arange(len(MODELS))[::-1]
    for row, (t, title, bname) in enumerate(TARGETS):
        base = r1[(r1.target == t) & (r1.analysis == "baseline") & (r1["sample"] == "all")].iloc[0]
        for c, inp in enumerate(INPUTS):
            ax = fig.add_subplot(gs[row, c])
            ax.axvspan(base.auc_pooled_ci_low, base.auc_pooled_ci_high, color=BAND[t], alpha=0.22, lw=0, zorder=0)
            ax.axvline(base.auc_pooled, color=BAND[t], lw=PT["line"], zorder=1)
            ck.add("mc", f"{base.auc_pooled:.3f}", f"{t} baseline")
            ax.axvline(0.5, color=pf.GREY, lw=2, ls=(0, (4, 3)), zorder=1)
            for y, m in zip(ys, MODELS):
                q = r1[(r1.target == t) & (r1.model == m) & (r1.input == inp) & (r1.analysis == "EEG alone vs baseline")]
                if q.empty:
                    ax.text(0.5, y, "–", ha="center", va="center", color="0.75", fontsize=PT["annot"])
                    continue
                q = q.iloc[0]
                ax.plot([q.auc_pooled_ci_low, q.auc_pooled_ci_high], [y, y], color="0.15", lw=PT["line"] + 1,
                        solid_capstyle="round", zorder=2)
                ax.plot(q.auc_within_fold_mean, y, marker="|", ms=26, mew=4, color="#0072B2", zorder=3)
                ax.plot(q.auc_pooled, y, "o", ms=20, mew=3.5, mec="0.1", mfc="white" if q.exploratory else "0.15", zorder=4)
                ax.text(min(q.auc_pooled_ci_high, 0.93) + 0.015, y + 0.3, ck.add("mc", f"{q.auc_pooled:.3f}", f"{t} {m} {inp}"),
                        ha="left", va="center", fontsize=PT["annot"] - 2,
                        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.85), zorder=5)
                ck.add("mc", f"{q.auc_pooled_ci_low:.3f}", f"{t} {m} {inp} lo")
                ck.add("mc", f"{q.auc_pooled_ci_high:.3f}", f"{t} {m} {inp} hi")
            ax.set_xlim(0.15, 1.08); ax.set_ylim(-0.6, len(MODELS) - 0.4)
            ax.set_xticks([0.25, 0.5, 0.75, 1.0], ["0.25", "0.5", "0.75", "1"])
            if c == 0:
                ax.set_yticks(ys, [LABEL[m] for m in MODELS], fontsize=PT["tick"] - 2)
                ax.text(-0.62, 1.16, title, transform=ax.transAxes, fontsize=PT["title"], fontweight="bold", va="bottom")
            else:
                ax.set_yticks(ys, [""] * len(ys)); ax.tick_params(axis="y", length=0)
            ax.set_title(inp, fontsize=PT["label"], pad=10)
            if row == 1:
                ax.set_xlabel("AUC (95% CI)")
            ax.grid(axis="y", color="0.92", lw=1.5); ax.set_axisbelow(True)
        # incremental delta AUC
        ax = fig.add_subplot(gs[row, 3])
        inc = r1[(r1.target == t) & (r1.analysis == "baseline + EEG vs baseline")]
        order = [(m, i) for m in MODELS for i in INPUTS if not inc[(inc.model == m) & (inc.input == i)].empty]
        yy = np.arange(len(order))[::-1]
        for y, (m, i) in zip(yy, order):
            q = inc[(inc.model == m) & (inc.input == i)].iloc[0]
            ax.plot([q.delta_ci_low, q.delta_ci_high], [y, y], color="0.15", lw=PT["line"], solid_capstyle="round", zorder=2)
            ax.plot(q.delta_vs_baseline, y, "D", ms=15, mew=3, mec="0.1", mfc="white" if q.exploratory else "0.15", zorder=3)
            ck.add("mc", f"{q.delta_vs_baseline:+.3f}", f"{t} inc {m} {i}")
        ax.axvline(0, color=pf.GREY, lw=2, zorder=1)
        lab = [f"{m.split(' (')[0].replace('Microstate LogReg', 'Microstate')} · {i}"
               + (" †" if m == "EEGNet" else "") for m, i in order]
        ax.set_yticks(yy, lab, fontsize=PT["annot"] - 3)
        ax.yaxis.tick_right(); ax.tick_params(axis="y", length=0)
        ax.set_ylim(-0.7, len(order) - 0.3)
        lim = max(0.2, np.nanmax(np.abs(inc[["delta_ci_low", "delta_ci_high"]].to_numpy())) + 0.02)
        ax.set_xlim(-lim, lim)
        ax.set_title(f"{bname} + EEG\nminus {bname}", fontsize=PT["annot"], pad=10)
        if row == 1:
            ax.set_xlabel("Δ AUC (paired 95% CI)")
        ax.spines["left"].set_visible(False)
    h = [Line2D([], [], marker="o", ls="none", ms=18, mew=3.5, mec="0.1", mfc="0.15", label="pre-specified"),
         Line2D([], [], marker="o", ls="none", ms=18, mew=3.5, mec="0.1", mfc="white", label="exploratory"),
         Line2D([], [], marker="|", ls="none", ms=24, mew=4, color="#0072B2", label="mean within-fold AUC"),
         Patch(fc="#E69F00", alpha=0.35, label="non-EEG reference: M0 (MoCA)"),
         Patch(fc="0.55", alpha=0.35, label="non-EEG reference: age + sex (PD)"),
         Line2D([], [], color=pf.GREY, lw=2, ls=(0, (4, 3)), label="chance")]
    fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, fontsize=PT["annot"], bbox_to_anchor=(0.5, 0.025))
    fig.text(0.5, 0.004, f"Pooled repeat-1 AUC, N = {ck.add('mc', '135', 'N')} (Spectral n = "
             f"{ck.add('mc', '110', 'spectral n')}); evaluation v2 folds. † EEGNet incremental = stacking on its "
             "out-of-fold logit (mildly optimistic)", ha="center", fontsize=PT["annot"] - 4, color=pf.GREY)
    ck.run()
    pf.save(fig, "fig_model_comparison_matched", pf.FULL_W)


# ---------------------------------------------------------------- compact poster version (slot 6)
F_PRE = ROOT / "results" / "exploratory" / "mc_prespecified_delta.csv"
COMPACT = [  # (model, input, row label); the first two are the pre-specified models
    ("Microstate LogReg", "Rest + Simon", "EEG_LogReg · Rest + Simon"),
    ("EEGNet", "Simon", "EEGNet · Simon"),
    ("Microstate LogReg", "Rest", "Microstates · Rest"),
    ("Microstate LogReg", "Simon", "Microstates · Simon"),
    ("EEGNet", "Rest", "EEGNet · Rest"),
    ("LaBraM", "Rest", "LaBraM · Rest"),
    ("LaBraM", "Simon", "LaBraM · Simon"),
    ("Spectral", "Rest", "Spectral · Rest (n = 110)"),
    ("Cz delta (Singh 2023)", "Simon", "Cz delta · Simon"),
]


def fig_model_comparison_v2():
    """38 x 18.5 cm, the poster's section-6 slot. MoCA < 26 (left), PD vs. control (right).
    Rows: the two pre-specified models together on top (filled), with their paired head-to-head
    delta AUC, then the exploratory models (hollow). Dot = pooled repeat-1 AUC with 95% CI; band =
    non-EEG baseline; number columns = AUC and incremental delta AUC (baseline + EEG minus
    baseline, repeat 1; * = paired 95% CI excludes 0; dagger = EEGNet by stacking)."""
    ck = pf.Checker("fig_model_comparison_v2")
    d = pd.read_csv(F_MC)
    r1 = d[d.folds == "repeat 1"]
    pre = pd.read_csv(F_PRE).set_index("target")
    fs, fn = PT["tick"] - 6, PT["annot"] - 6
    fig = plt.figure(figsize=(pf.HALF_W, 18.5 * pf.CM))
    gs = fig.add_gridspec(1, 5, width_ratios=[1, 0.52, 0.12, 1, 0.52], wspace=0.04,
                          left=0.245, right=0.995, top=0.85, bottom=0.215)
    ys = np.array([10.0, 9.0, 6.6, 5.6, 4.6, 3.6, 2.6, 1.6, 0.6])
    for c, (t, title, bname) in enumerate(TARGETS):
        ax = fig.add_subplot(gs[0, 3 * c]); tx = fig.add_subplot(gs[0, 3 * c + 1], sharey=ax)
        tx.axis("off"); tx.set_xlim(0, 1)
        base = r1[(r1.target == t) & (r1.analysis == "baseline") & (r1["sample"] == "all")].iloc[0]
        ax.axvspan(base.auc_pooled_ci_low, base.auc_pooled_ci_high, color=BAND[t], alpha=0.25, lw=0, zorder=0)
        ax.axvline(base.auc_pooled, color=BAND[t], lw=PT["line"], zorder=1)
        ax.axvline(0.5, color=pf.GREY, lw=2, ls=(0, (4, 3)), zorder=1)
        ck.add("mc", f"{base.auc_pooled:.3f}", f"{t} baseline")
        for y, (m, inp, _) in zip(ys, COMPACT):
            q = r1[(r1.target == t) & (r1.model == m) & (r1.input == inp)]
            a = q[q.analysis == "EEG alone vs baseline"].iloc[0]
            i = q[q.analysis == "baseline + EEG vs baseline"].iloc[0]
            ax.plot([a.auc_pooled_ci_low, a.auc_pooled_ci_high], [y, y], color="0.15", lw=PT["line"],
                    solid_capstyle="round", zorder=2)
            ax.plot(a.auc_pooled, y, "o", ms=12, mew=2.5, mec="0.1", mfc="white" if a.exploratory else "0.15", zorder=3)
            ck.add("mc", f"{a.auc_pooled_ci_low:.3f}", f"{t} {m} {inp} lo")
            ck.add("mc", f"{a.auc_pooled_ci_high:.3f}", f"{t} {m} {inp} hi")
            sig = i.delta_ci_low > 0 or i.delta_ci_high < 0
            w = "bold" if not a.exploratory else "normal"
            tx.text(0.04, y, ck.add("mc", f"{a.auc_pooled:.3f}", f"{t} {m} {inp}"), ha="left", va="center",
                    fontsize=fn, fontweight=w)
            tx.text(0.47, y, ck.add("mc", f"{i.delta_vs_baseline:+.3f}", f"{t} inc {m} {inp}").replace("-", pf.MINUS)
                    + ("*" if sig else "") + ("†" if m == "EEGNet" else ""), ha="left", va="center",
                    fontsize=fn, fontweight="bold" if sig else "normal")
        h = pre.loc[t]
        txt = (f"EEGNet − EEG_LogReg: {ck.add('mc', f'{h.delta_eegnet_minus_logreg:+.3f}', f'{t} h2h')} "
               f"[{ck.add('mc', f'{h.delta_ci_low:+.3f}', f'{t} h2h lo')}, "
               f"{ck.add('mc', f'{h.delta_ci_high:+.3f}', f'{t} h2h hi')}]").replace("-", pf.MINUS)
        ax.text(0.03, 7.95, txt.replace("EEG_LogReg", "EEG_LogReg"), transform=ax.get_yaxis_transform(),
                ha="left", va="center", fontsize=fn - 3, color=pf.GREY,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9), zorder=6)
        for a_ in (ax, tx):
            a_.axhline(7.35, color="0.75", lw=1.5, zorder=0)
        ax.set_xlim(0.2, 1.0); ax.set_ylim(0.0, 10.7)
        ax.set_xticks([0.25, 0.5, 0.75, 1.0], ["0.25", "0.5", "0.75", "1"], fontsize=fs)
        ax.set_xlabel("AUC (95% CI)", fontsize=fs)
        ax.set_title(title, fontsize=PT["label"] - 4, pad=30, x=0.75)
        tx.text(0.04, 10.75, "AUC", ha="left", va="bottom", fontsize=fn - 3, color=pf.GREY)
        tx.text(0.47, 10.75, "Δ + EEG", ha="left", va="bottom", fontsize=fn - 3, color=pf.GREY)
        if c == 0:
            ax.set_yticks(ys, [lab for *_, lab in COMPACT], fontsize=fs)
            for k in (0, 1):
                ax.get_yticklabels()[k].set_fontweight("bold")
            for yy, s in ((10.75, "Pre-specified"), (7.15, "Exploratory")):
                ax.text(-0.02, yy, s, transform=ax.get_yaxis_transform(), ha="right", va="bottom",
                        fontsize=fn - 3, color=pf.GREY, style="italic")
        else:
            ax.tick_params(axis="y", labelleft=False)
        ax.tick_params(axis="y", length=0)
    hd = [Line2D([], [], marker="o", ls="none", ms=11, mew=2.5, mec="0.1", mfc="0.15", label="pre-specified"),
          Line2D([], [], marker="o", ls="none", ms=11, mew=2.5, mec="0.1", mfc="white", label="exploratory"),
          Patch(fc="#E69F00", alpha=0.35, label="M0 (age, sex, group)"),
          Patch(fc="0.55", alpha=0.35, label="age + sex"),
          Line2D([], [], color=pf.GREY, lw=2, ls=(0, (4, 3)), label="chance")]
    fig.legend(handles=hd, loc="lower center", ncol=5, frameon=False, fontsize=fn - 3,
               bbox_to_anchor=(0.5, 0.04), handletextpad=0.4, columnspacing=1.2)
    fig.text(0.5, 0.008, f"Repeat 1, N = {ck.add('mc', '135', 'N')} (Spectral n = {ck.add('mc', '110', 'n')}); "
             "v2 folds. Δ + EEG = baseline + EEG minus baseline; * paired 95% CI excludes 0; "
             "† EEGNet by stacking (mildly optimistic).", ha="center", fontsize=fn - 6, color=pf.GREY)
    ck.run()
    pf.save(fig, "fig_model_comparison_v2", pf.HALF_W)


if __name__ == "__main__":
    fig_model_comparison_matched()
    fig_model_comparison_v2()
