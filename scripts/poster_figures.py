"""Poster figures at print size (A0 portrait), from committed results only.

No new analyses: every value is read from a committed results file (group means and
t-CIs of per-subject values are the only arithmetic). After each figure is drawn,
every number it draws or annotates is checked against poster/results_summary.md;
the script fails on the first mismatch.

Run from the repo root with the project environment (needs mne + pycrostates for the
template maps):

    .venv/bin/python scripts/poster_figures.py

Outputs: poster/figures/print/<name>.{pdf,svg,png} (vector PDF/SVG; PNG preview at 300 dpi).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "poster" / "figures" / "print"
SUMMARY = ROOT / "poster" / "results_summary.md"

# ------------------------------------------------------------------ inputs (all committed)
F_FLOW = ROOT / "results/tables/subject_flow.csv"
F_P4A = ROOT / "results/features/p4a_generalization.csv"
F_P24 = ROOT / "P2_4_bohyeon/results/p2_4_permutation_tests.csv"
F_CONFLICT = ROOT / "seonwoo_S1-S6_review/results/features/conflict.csv"
F_SAMPLES = ROOT / "results/tables/samples.csv"
F_TC = ROOT / "seonwoo_S1-S6_review/results/figures/seonwoo_state_probabilities.csv"
F_CLUST = ROOT / "seonwoo_S1-S6_review/results/stats/seonwoo_conflict_clusters.csv"
F_P3 = ROOT / "results/features/phase3_model_comparison.csv"
F_P4B = ROOT / "results/features/p4b_eegnet_vs_logistic.csv"
F_KVAL = ROOT / "results/k_validation/subset_stability_summary.csv"
F_SPEC = ROOT / "results/exploratory/spectral_baseline.csv"      # exploratory (Dec 6)
F_FOUND = ROOT / "results/exploratory/foundation_probe.csv"      # exploratory (Dec 6)

# ------------------------------------------------------------------ physical size and style
CM = 1 / 2.54
FULL_W, HALF_W = 78 * CM, 38 * CM            # 30.7 in, 15.0 in
# Final heights on the poster (Canva layout, Dec 8; poster/content_plan.md): figures are drawn at the size they are printed
SUBSET_W = 55 * CM                           # fig_subset_stability sits next to the "Why K = 5" box
PT = dict(label=28, tick=24, title=32, annot=22, line=3.0)

# One palette everywhere (Okabe-Ito, colorblind-safe). Groups and states never share a color.
GROUP = {"PD": "#D55E00", "Control": "#0072B2"}
STATE = {"A": "#E69F00", "B": "#56B4E9", "C": "#009E73", "D": "#CC79A7", "E": "#6A3D9A"}
TASK_MARKER = {"Simon": "o", "Oddball": "s", "IntervalTiming": "^"}
TASK_NAME = {"Simon": "Simon", "Oddball": "Oddball", "IntervalTiming": "Timing"}
GREY = "0.35"
MINUS = "−"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": PT["annot"],
    "axes.labelsize": PT["label"], "axes.titlesize": PT["title"], "axes.titleweight": "bold",
    "xtick.labelsize": PT["tick"], "ytick.labelsize": PT["tick"],
    "legend.fontsize": PT["annot"], "legend.title_fontsize": PT["annot"],
    "lines.linewidth": PT["line"], "lines.markersize": 16,
    "axes.linewidth": 2.5, "xtick.major.width": 2.5, "ytick.major.width": 2.5,
    "xtick.major.size": 10, "ytick.major.size": 10,
    "errorbar.capsize": 8,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.unicode_minus": True,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    "savefig.facecolor": "white",
})


def fmt(x: float, nd: int = 2, sign: bool = True) -> str:
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return s.replace("-", MINUS)


# ------------------------------------------------------------------ check against results_summary.md
_SUMMARY = SUMMARY.read_text()
_SECTIONS = {
    "flow": "## 0. Subject flow",
    "f1": "## Finding 1",
    "f2": "## Finding 2",
    "f3": "## Finding 3",
    "kval": "## K validation",
    "expl": "## Exploratory",
}


def _section(key: str) -> str:
    start = _SUMMARY.index(_SECTIONS[key])
    nxt = _SUMMARY.find("\n## ", start + 4)
    return _SUMMARY[start: nxt if nxt > 0 else None].replace("-", MINUS)


class Checker:
    """Collects every number a figure draws or annotates and asserts each is in results_summary.md."""

    def __init__(self, figure: str):
        self.figure, self.items = figure, []

    def add(self, section: str, value: str, what: str):
        self.items.append((section, value.replace("-", MINUS), what))
        return value

    def run(self):
        bad = []
        for section, value, what in self.items:
            text = _section(section)
            # the number must appear as a whole token (no digit/point directly before or after)
            pat = r"(?<![\d.])" + re.escape(value) + r"(?![\d])"
            if not re.search(pat, text):
                bad.append(f"  {what}: '{value}' not found in section {_SECTIONS[section]!r}")
        if bad:
            raise AssertionError(f"[{self.figure}] numbers do not match poster/results_summary.md:\n" + "\n".join(bad))
        print(f"[check] {self.figure}: {len(self.items)} numbers match results_summary.md")


def save(fig, name: str, width_in: float):
    w, h = fig.get_size_inches()
    assert abs(w - width_in) < 1e-6, f"{name}: width {w:.2f} in != {width_in:.2f} in"
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "svg"):
        fig.savefig(OUT / f"{name}.{ext}")
    fig.savefig(OUT / f"{name}.png", dpi=300)
    plt.close(fig)
    print(f"Saved {name}: {w * 2.54:.1f} x {h * 2.54:.1f} cm (pdf, svg, png 300 dpi)")


# ================================================================== a. template maps
def fig_templates():
    import mne
    from src import io as pio, microstates as ms
    mne.set_log_level("ERROR")
    cfg = pio.load_config()
    tpl = ms.load_templates(5, cfg)
    names = list(tpl.cluster_names)
    assert names == ["A", "B", "C", "D", "E"], names
    maps = tpl.cluster_centers_
    vmax = np.abs(maps).max()
    ck = Checker("fig_templates_K5")

    fig = plt.figure(figsize=(FULL_W, 8.6))
    gs = fig.add_gridspec(1, 6, width_ratios=[1, 1, 1, 1, 1, 0.07], wspace=0.12, left=0.01, right=0.95, top=0.86, bottom=0.14)
    for i, name in enumerate(names):
        ax = fig.add_subplot(gs[0, i])
        im, _ = mne.viz.plot_topomap(maps[i], tpl.info, axes=ax, show=False, cmap="RdBu_r", vlim=(-vmax, vmax),
                                     contours=6, sensors=False, outlines="head", sphere="auto")
        for ln in ax.lines:
            ln.set_linewidth(PT["line"])
        for c in ax.collections:
            if hasattr(c, "set_linewidth") and c is not im:
                c.set_linewidth(1.8)
        ax.set_title(name, fontsize=PT["title"] + 12, color=STATE[name], pad=14)
    cax = fig.add_subplot(gs[0, 5])
    cb = fig.colorbar(im, cax=cax)
    cb.set_ticks([-vmax, 0, vmax], labels=[MINUS, "0", "+"])
    cb.ax.tick_params(labelsize=PT["tick"] + 6, width=2.5, length=10)
    cb.set_label("Normalized amplitude (a.u.)", fontsize=PT["label"])
    n_fit = 139
    fig.text(0.48, 0.035, f"K = 5 shared templates, fit on Rest + Simon of {ck.add('flow', str(n_fit), 'template subjects')} people.  "
             "Polarity is arbitrary: a map and its sign-inverse are the same state.",
             ha="center", fontsize=PT["annot"] + 2, color=GREY)
    ck.run()
    save(fig, "fig_templates_K5", FULL_W)


# ================================================================== b. subject flow
def fig_subject_flow():
    flow = pd.read_csv(F_FLOW)
    step = lambda sec, name: flow[(flow.section == sec) & (flow.step == name)].iloc[0]
    groups = lambda r: dict(re.findall(r"(PD|Control) (\d+)", r.groups))
    main = [
        ("Rest recorded", step("rest_simon_paired_flow", "Rest recording (has_rest == 1)")),
        ("Simon recorded", step("rest_simon_paired_flow", "Simon recording (has_simon == 1)")),
        ("Simon trial-status exclusion", step("rest_simon_paired_flow", "Final paired N (Rest and Simon rules)")),
        ("Recording QC (K = 5)", step("rest_simon_paired_flow", "Paired after K5 recording QC (primary)")),
        ("≥ 40 trials / condition\nconflict analyses", step("rest_simon_paired_flow", "K5 paired after >= 40 trials/condition")),
        ("Complete covariates\nprediction (Phase 3, EEGNet)", step("explain_phase3_prediction_135", "Phase 3 prediction sample (config phase3.sample: N = 135, 88 PD / 47 control)")),
    ]
    side = [
        ("Oddball", step("oddball_flow", "Oddball final N after K5 QC"), step("oddball_flow", "Oddball and Rest (both after K5 QC): Task - Rest tests")),
        ("Interval Timing", step("timing_flow", "IntervalTiming final N after K5 QC"), step("timing_flow", "IntervalTiming and Rest (both after K5 QC): Task - Rest tests")),
    ]
    ck = Checker("fig_subject_flow")
    fig = plt.figure(figsize=(HALF_W, 17.0))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 113); ax.axis("off")

    bw, bh, x0, step_y = 52, 12.0, 2, 18.5
    ys = [99 - i * step_y for i in range(len(main))]
    for i, (label, r) in enumerate(main):
        g = groups(r); n = int(r.n)
        txt = (f"{label}\nN = {ck.add('flow', str(n), label)}  "
               f"({ck.add('flow', g['PD'], label + ' PD')} PD / {ck.add('flow', g['Control'], label + ' control')} control)")
        last = i == len(main) - 1
        ax.add_patch(FancyBboxPatch((x0, ys[i]), bw, bh, boxstyle="round,pad=0.4,rounding_size=1.5",
                                    fc="#F2F2F2" if not last else "#FFF4E5", ec="0.2", lw=PT["line"]))
        ax.text(x0 + bw / 2, ys[i] + bh / 2, txt, ha="center", va="center", fontsize=PT["annot"] + 1,
                fontweight="bold" if last else "normal", linespacing=1.35)
        if i:
            prev = int(main[i - 1][1].n); removed = prev - n
            ax.annotate("", xy=(x0 + bw / 2, ys[i] + bh + 0.6), xytext=(x0 + bw / 2, ys[i - 1] - 0.6),
                        arrowprops=dict(arrowstyle="-|>", lw=PT["line"], color="0.2", mutation_scale=34))
            ax.text(x0 + bw / 2 + 2, (ys[i] + bh + ys[i - 1]) / 2, f"{MINUS}{ck.add('flow', str(removed), label + ' removed')}",
                    ha="left", va="center", fontsize=PT["annot"], color=GREY)
    # side branches from the Rest box: one dashed elbow connector (Oddball and Timing use the same templates)
    sx, sw, sh, jx = 64, 34, 12.0, 59
    side_y = [ys[1] - 2, ys[2] - 6]
    ry = ys[0] + bh / 2
    ax.plot([x0 + bw + 0.6, jx, jx], [ry, ry, side_y[-1] + sh / 2], color="0.35", lw=PT["line"], ls=(0, (4, 2)))
    ax.text(jx + 1.5, ry + 1.2, "same templates,\nother tasks", ha="left", va="bottom", fontsize=PT["annot"],
            color=GREY, style="italic", linespacing=1.2)
    for (label, task_r, test_r), y in zip(side, side_y):
        g = groups(task_r)
        txt = (f"{label}\nN = {ck.add('flow', str(int(task_r.n)), label)} "
               f"({ck.add('flow', g['PD'], label + ' PD')} / {ck.add('flow', g['Control'], label + ' C')})\n"
               f"tests: N = {ck.add('flow', str(int(test_r.n)), label + ' test N')}")
        ax.add_patch(FancyBboxPatch((sx, y), sw, sh, boxstyle="round,pad=0.4,rounding_size=1.5", fc="white", ec="0.2",
                                    lw=PT["line"], ls=(0, (4, 2))))
        ax.text(sx + sw / 2, y + sh / 2, txt, ha="center", va="center", fontsize=PT["annot"], linespacing=1.3)
        ax.annotate("", xy=(sx - 0.6, y + sh / 2), xytext=(jx, y + sh / 2),
                    arrowprops=dict(arrowstyle="-|>", lw=PT["line"], color="0.35", mutation_scale=34))
    ck.run()
    save(fig, "fig_subject_flow", HALF_W)


# ================================================================== c. E across tasks
def fig_E_across_tasks():
    d = pd.read_csv(F_P4A)
    ck = Checker("fig_E_across_tasks")
    tests = [("task_minus_rest", "Task − Rest (pp)", "Task − Rest coverage"),
             ("pd_minus_control", "PD − control (pp)", "PD − control coverage (age + sex adjusted)")]
    fig, axes = plt.subplots(1, 2, figsize=(FULL_W, 14 * CM), sharey=False)
    off = {"Simon": -0.24, "Oddball": 0.0, "IntervalTiming": 0.24}
    n_task = {}
    for ax, (test, ylab, title) in zip(axes, tests):
        ax.axhline(0, color=GREY, lw=2)
        for xi, state in enumerate("ABCDE"):
            if xi % 2 == 0:
                ax.axvspan(xi - 0.5, xi + 0.5, color="0.95", zorder=0, lw=0)
            for task in ("Simon", "Oddball", "IntervalTiming"):
                r = d[(d.test == test) & (d.task == task) & (d.state == state)].iloc[0]
                n_task.setdefault(task, int(r.n))
                assert n_task[task] == int(r.n), (task, test, r.n)
                sig = r.q < 0.05
                for v, w in ((r.estimate, "estimate"), (r.ci_low, "CI low"), (r.ci_high, "CI high")):
                    ck.add("f1", fmt(v), f"{test} {task} {state} {w}")
                ck.add("f1", f"{r.q:.3f}", f"{test} {task} {state} q")
                x = xi + off[task]
                ax.plot([x, x], [r.ci_low, r.ci_high], color=STATE[state], lw=PT["line"] + 0.5, solid_capstyle="round", zorder=2)
                ax.plot(x, r.estimate, marker=TASK_MARKER[task], ms=19, mew=3.5, mec=STATE[state],
                        mfc=STATE[state] if sig else "white", ls="none", zorder=3)
        ax.set_xticks(range(5), list("ABCDE"))
        for t, s in zip(ax.get_xticklabels(), "ABCDE"):
            t.set_color(STATE[s]); t.set_fontweight("bold"); t.set_fontsize(PT["tick"] + 6)
        ax.set_xlim(-0.6, 4.6); ax.set_ylabel(ylab)
        ax.set_title(title, pad=12)
    handles = [Line2D([], [], marker=TASK_MARKER[t], ls="none", ms=19, mew=3.5, mec="0.2", mfc="0.2",
                      label=f"{TASK_NAME[t]} (N = {ck.add('f1', str(n_task[t]), t + ' N')})") for t in TASK_MARKER]
    handles += [Line2D([], [], marker="o", ls="none", ms=19, mew=3.5, mec="0.2", mfc="0.2", label="filled: q < 0.05"),
                Line2D([], [], marker="o", ls="none", ms=19, mew=3.5, mec="0.2", mfc="white", label="hollow: q ≥ 0.05")]
    fig.legend(handles=handles, loc="lower center", ncol=5, frameon=False, fontsize=PT["annot"] + 2,
               bbox_to_anchor=(0.5, 0.0), handletextpad=0.3, columnspacing=1.6)
    fig.subplots_adjust(left=0.065, right=0.99, top=0.88, bottom=0.25, wspace=0.16)
    ck.run()
    save(fig, "fig_E_across_tasks", FULL_W)


# ================================================================== d. conflict N2 by group
def fig_conflict_N2_by_group():
    p24 = pd.read_csv(F_P24)
    r = p24[(p24.analysis == "freedman_lane") & (p24.window == "n2") & (p24.feature == "delta_C")].iloc[0]
    c = pd.read_csv(F_CONFLICT)
    # P2.4 sample: conflict.csv subjects with sex recorded F/M (sub-P069 excluded); group is encoded in the ID
    c = c[c.subject_id != "sub-P069"].copy()
    c["group"] = np.where(c.subject_id.str.startswith("sub-P"), "PD", "Control")
    c["dC"] = c.simon_conflict_n2_C * 100
    assert len(c) == r.n and (c.group == "PD").sum() == r.n_pd, (len(c), r.n)
    ck = Checker("fig_conflict_N2_by_group")
    sf = p24[(p24.analysis == "sign_flip") & (p24.window == "n2") & (p24.feature == "delta_C")].set_index("group")

    # Horizontal layout (Dec 8): the poster slot is 38 x 14 cm, too short for a vertical strip plot
    fig, ax = plt.subplots(figsize=(HALF_W, 14 * CM))
    rng = np.random.default_rng(0)      # jitter only
    ypos = {"Control": 1.0, "PD": 0.0}
    for g in ["Control", "PD"]:
        x = c.loc[c.group == g, "dC"].to_numpy(); n = len(x); y0 = ypos[g]
        m = x.mean(); h = stats.t.ppf(0.975, n - 1) * x.std(ddof=1) / np.sqrt(n)
        assert np.isclose(m, sf.loc[g, "estimate"] * 100), (g, m)       # same mean as the committed P2.4 file
        ax.scatter(x, y0 + 0.1 + rng.uniform(-0.12, 0.12, n), s=70, color=GROUP[g], alpha=0.45, lw=0, zorder=2)
        ax.errorbar(m, y0 - 0.25, xerr=h, fmt="o", color="0.1", mfc=GROUP[g], mec="0.1", ms=20, mew=3,
                    elinewidth=PT["line"] + 1, capsize=10, capthick=PT["line"] + 1, zorder=4)
        ax.text(m + h + 0.6, y0 - 0.25, f"{ck.add('f2', fmt(m), g + ' mean')} pp [{ck.add('f2', fmt(m - h), g + ' CI low')}, "
                f"{ck.add('f2', fmt(m + h), g + ' CI high')}]", va="center", ha="left", fontsize=PT["annot"], zorder=5,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.9))
        ck.add("f2", str(n), g + " n")
    ax.axvline(0, color=GREY, lw=2)
    ax.set_yticks([ypos["Control"], ypos["PD"]],
                  [f"Control\n(n = {(c.group == 'Control').sum()})", f"PD\n(n = {(c.group == 'PD').sum()})"])
    for t, g in zip(ax.get_yticklabels(), ["Control", "PD"]):
        t.set_color(GROUP[g]); t.set_fontweight("bold")
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(-0.5, 1.35)
    ax.set_xlabel("Conflict effect on C in N2 (pp)")
    ax.set_title(f"PD − control: {ck.add('f2', fmt(r.estimate * 100), 'group diff')} pp,  "
                 f"p_FWER = {ck.add('f2', f'{r.p_fwer_maxstat:.3f}', 'p_FWER')}", loc="left", fontsize=PT["annot"] + 6, pad=10)
    assert round(r.p_fwer_maxstat, 3) == 0.004, r.p_fwer_maxstat
    fig.text(0.02, 0.015, "Incongruent − congruent, 200–350 ms after the cue; dots = people;\n"
             "marker = group mean ± 95% CI; test adjusted for age + sex",
             ha="left", va="bottom", fontsize=PT["annot"], color=GREY)
    # Interaction p (group x window) is not plotted: not committed (results_summary.md D12).
    fig.subplots_adjust(left=0.2, right=0.98, top=0.88, bottom=0.36)
    ck.run()
    save(fig, "fig_conflict_N2_by_group", HALF_W)


# ================================================================== e. pooled time course
def fig_conflict_timecourse_pooled():
    tc = pd.read_csv(F_TC)
    cl = pd.read_csv(F_CLUST)
    cl = cl[cl.passes_cluster_threshold]
    ck = Checker("fig_conflict_timecourse_pooled")
    n = int(tc.n_paired_subjects.iloc[0]); assert (tc.n_paired_subjects == n).all()
    fig, axes = plt.subplots(2, 1, figsize=(HALF_W, 15.0), sharex=True)
    for ax, s in zip(axes, ["C", "E"]):
        d = tc[tc.state == s]
        t, m, e = d.time_ms.to_numpy(), d.inc_minus_con_mean.to_numpy() * 100, d.inc_minus_con_sem.to_numpy() * 100
        ax.axvspan(200, 350, color="0.88", lw=0, zorder=0)
        ax.axhline(0, color=GREY, lw=2); ax.axvline(0, color=GREY, lw=2, ls=(0, (4, 3)))
        ax.fill_between(t, m - e, m + e, color=STATE[s], alpha=0.25, lw=0)
        ax.plot(t, m, color=STATE[s], lw=PT["line"] + 1)
        ylo, yhi = -3.2, 3.2; ax.set_ylim(ylo, yhi)
        for _, c in cl[cl.state == s].iterrows():
            a, b = c.first_sample_ms, c.last_sample_ms
            ax.axvspan(a, b, ymin=0.02, ymax=0.08, color="0.1", lw=0)
            ax.text((a + b) / 2, ylo + 0.75, f"{ck.add('f2', f'{a:.0f}', s + ' cluster start')}–{ck.add('f2', f'{b:.0f}', s + ' cluster end')} ms, "
                    f"p_FWER = {ck.add('f2', f'{c.p_fwer:.4f}'.rstrip('0'), s + ' cluster p')}", ha="center", va="bottom", fontsize=PT["annot"])
        ax.text(275, yhi - 0.15, "N2", ha="center", va="top", fontsize=PT["annot"] + 2, fontweight="bold", color="0.3")
        ax.set_ylabel(f"Δ P({s}), pp")
        ax.text(-190, yhi - 0.15, s, ha="left", va="top", fontsize=PT["title"] + 8, fontweight="bold", color=STATE[s])
    axes[1].set_xlabel("Time from cue onset (ms)"); axes[1].set_xlim(-200, 800)
    fig.text(0.56, 0.012, f"Groups pooled, N = {ck.add('f2', str(n), 'pooled N')}; mean ± SEM, incongruent − congruent; "
             "bars = significant clusters", ha="center", fontsize=PT["annot"], color=GREY)
    fig.subplots_adjust(left=0.17, right=0.97, top=0.98, bottom=0.11, hspace=0.12)
    ck.run()
    save(fig, "fig_conflict_timecourse_pooled", HALF_W)


# ================================================================== f. prediction
def fig_prediction():
    p3 = pd.read_csv(F_P3); p4 = pd.read_csv(F_P4B)
    ck = Checker("fig_prediction")
    get = lambda a, m, met: p3[(p3.analysis == a) & (p3["sample"] == "all") & (p3.model == m) & (p3.metric == met)].iloc[0]
    fig = plt.figure(figsize=(HALF_W, 21.0))
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1], hspace=0.5)
    a1 = fig.add_subplot(gs[0, :])

    # panel 1: Phase 3, repeat-averaged AUC; interval = 2.5-97.5% of the 20 per-repeat AUCs (no committed CI, D14)
    models = ["M0", "M1", "M2", "M3"]
    for i, m in enumerate(models):
        ra = get("cv20", m, "auc_repeat_averaged_prob").value
        rr = get("cv20", m, "auc_mean_over_repeats")
        a1.plot([i, i], [rr.ci_low, rr.ci_high], color="0.35", lw=PT["line"] + 3, solid_capstyle="round", alpha=0.6)
        a1.plot(i, ra, "o", ms=22, color="0.15")
        a1.text(i + 0.12, ra, ck.add("f3", f"{ra:.3f}", m + " AUC"), va="center", fontsize=PT["annot"])
        ck.add("f3", f"{rr.ci_low:.3f}", m + " range low"); ck.add("f3", f"{rr.ci_high:.3f}", m + " range high")
    da = p3[(p3.analysis == "delta_auc_primary")].iloc[0]
    a1.axhline(0.5, color=GREY, lw=2, ls=(0, (4, 3))); a1.text(3.45, 0.505, "chance", ha="right", va="bottom", fontsize=PT["annot"], color=GREY)
    a1.set_xticks(range(4), models); a1.set_xlim(-0.4, 3.5); a1.set_ylim(0.45, 0.9)
    a1.set_ylabel("AUC, MoCA < 26")
    a1.set_title("Nested models: repeat-averaged AUC", pad=16, loc="left")
    a1.text(0.03, 0.96, f"M3 − M2: ΔAUC = {ck.add('f3', fmt(da.value, 3), 'dAUC')} "
            f"[{ck.add('f3', fmt(da.ci_low, 3), 'dAUC lo')}, {ck.add('f3', fmt(da.ci_high, 3), 'dAUC hi')}]",
            transform=a1.transAxes, va="top", ha="left", fontsize=PT["annot"] + 2, fontweight="bold")
    a1.text(0.0, -0.14, "M0 age, sex, group · M1 + behavior · M2 + Rest E, B · M3 + task microstates\n"
            "bar = range of AUC over 20 CV repeats (2.5–97.5%)", transform=a1.transAxes, va="top", fontsize=PT["annot"], color=GREY)

    # panels 2-3: EEG-only model comparison (replaces the Dec 5 EEGNet-vs-logistic panel)
    _model_comparison(fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1]), ck)
    _model_comparison_legend(fig, 0.0)
    fig.text(0.55, 0.075, f"Bottom: repeat-1 AUC, N = {ck.add('expl', '135', 'N')}; Spectral: 20-repeat averaged, "
             f"n = {ck.add('expl', '110', 'spectral n')} (P2.8 QC)", ha="center", fontsize=PT["annot"], color=GREY)
    fig.subplots_adjust(left=0.24, right=0.97, top=0.955, bottom=0.15, wspace=0.08)
    ck.run()
    save(fig, "fig_prediction", HALF_W)


# ================================================================== f2. EEG-only model comparison
# Order top to bottom; filled = main analyses, hollow = exploratory (added Dec 6, after the main results).
COMPARISON = [("EEG_LogReg", "EEG_LogReg\n(microstates)", False), ("Spectral", "Spectral\n(n = 110)", True),
              ("EEGNet", "EEGNet", False), ("LaBraM_probe", "LaBraM probe", True)]


def _comparison_rows(target: str) -> dict:
    """AUC rows: repeat 1 (EEG_LogReg, EEGNet from P4b; LaBraM), Spectral 20-repeat averaged (n = 110)."""
    p4, sp, fo = pd.read_csv(F_P4B), pd.read_csv(F_SPEC), pd.read_csv(F_FOUND)
    one = lambda d, **kw: d.loc[np.logical_and.reduce([d[k] == v for k, v in kw.items()])].iloc[0]
    return {
        "EEG_LogReg": one(p4, target=target, model="EEG_LogReg", folds="repeat 1"),
        "EEGNet": one(p4, target=target, model="EEGNet", folds="repeat 1"),
        "LaBraM_probe": one(fo, target=target, model="LaBraM_probe", folds="repeat 1"),
        "Spectral": one(sp, target=target, sample="spectral_qc", model="Spectral",
                        folds="20 repeats, averaged probabilities"),
        "M0": one(fo, target=target, model="M0", folds="repeat 1"),
    }


def _model_comparison(ax_moca, ax_pd, ck):
    ys = np.arange(len(COMPARISON))[::-1]
    for ax, (t, title) in zip((ax_moca, ax_pd), (("moca", "MoCA < 26"), ("diagnosis", "PD vs. control"))):
        rows = _comparison_rows(t)
        b = rows["M0"]
        lo, hi = ck.add("expl", f"{b.auc_ci_low:.3f}", t + " M0 lo"), ck.add("expl", f"{b.auc_ci_high:.3f}", t + " M0 hi")
        if t == "moca":      # M0 = age, sex, group: shaded band
            ax.axvspan(b.auc_ci_low, b.auc_ci_high, color="#E69F00", alpha=0.22, lw=0, zorder=0)
            ax.axvline(b.auc, color="#E69F00", lw=PT["line"], zorder=1)
            lab = f"M0 {ck.add('expl', f'{b.auc:.3f}', 'moca M0')}"
        else:                # M0 contains group (= the label): age + sex baseline only, dashed band
            ax.axvspan(b.auc_ci_low, b.auc_ci_high, fc="0.93", ec="0.45", ls=(0, (4, 3)), lw=2, zorder=0)
            ax.axvline(b.auc, color="0.45", lw=2, ls=(0, (4, 3)), zorder=1)
            lab = f"age + sex {ck.add('expl', f'{b.auc:.3f}', 'diagnosis age+sex')}"
        ax.text(b.auc, len(COMPARISON) - 0.45, lab, ha="center", va="bottom", fontsize=PT["annot"],
                color="#B07700" if t == "moca" else "0.35", fontweight="bold", zorder=4, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))
        for y, (m, _, expl) in zip(ys, COMPARISON):
            r = rows[m]
            ax.plot([r.auc_ci_low, r.auc_ci_high], [y, y], color="0.15", lw=PT["line"] + 1, solid_capstyle="round", zorder=2)
            ax.plot(r.auc, y, "o", ms=22, mew=3.5, mec="0.1", mfc="white" if expl else "0.15", zorder=3)
            ax.text(r.auc_ci_high + 0.02, y, ck.add("expl", f"{r.auc:.3f}", f"{t} {m}"), va="center", ha="left",
                    fontsize=PT["annot"], zorder=4, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))
            ck.add("expl", f"{r.auc_ci_low:.3f}", f"{t} {m} lo"); ck.add("expl", f"{r.auc_ci_high:.3f}", f"{t} {m} hi")
            ck.add("expl", str(int(r.n)), f"{t} {m} n")
        ax.axvline(0.5, color=GREY, lw=2, ls=(0, (4, 3)), zorder=1)
        ax.text(0.49, -0.5, "chance", ha="right", va="bottom", fontsize=PT["annot"], color=GREY)
        ax.set_xlim(0.05, 1.0); ax.set_ylim(-0.6, len(COMPARISON) + 0.35)
        ax.set_xticks([0.2, 0.5, 0.8])
        ax.set_xlabel("AUC (95% CI)")
        ax.set_title(title, pad=16, loc="left")
    ax_moca.set_yticks(ys, [lab for _, lab, _ in COMPARISON])
    ax_pd.set_yticks(ys, [""] * len(ys)); ax_pd.tick_params(axis="y", length=0)


def _model_comparison_legend(fig, y):
    h = [Line2D([], [], marker="o", ls="none", ms=20, mew=3.5, mec="0.1", mfc="0.15", label="main analysis"),
         Line2D([], [], marker="o", ls="none", ms=20, mew=3.5, mec="0.1", mfc="white", label="exploratory"),
         Patch(fc="#E69F00", alpha=0.35, label="M0 age, sex, group"),
         Patch(fc="0.93", ec="0.45", ls=(0, (4, 3)), lw=2, label="age + sex (PD)")]
    fig.legend(handles=h, loc="lower center", ncol=2, frameon=False, fontsize=PT["annot"], bbox_to_anchor=(0.55, y),
               handletextpad=0.4, columnspacing=1.4)


def fig_model_comparison():
    ck = Checker("fig_model_comparison")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(HALF_W, 18.5 * CM))
    _model_comparison(a1, a2, ck)
    _model_comparison_legend(fig, 0.0)
    fig.text(0.55, 0.165, f"Repeat-1 AUC, N = {ck.add('expl', '135', 'N')}; Spectral: 20-repeat averaged, "
             f"n = {ck.add('expl', '110', 'spectral n')} (P2.8 QC)", ha="center", fontsize=PT["annot"], color=GREY)
    fig.subplots_adjust(left=0.24, right=0.97, top=0.92, bottom=0.35, wspace=0.08)
    ck.run()
    save(fig, "fig_model_comparison", HALF_W)


# ================================================================== g. subset stability (K validation)
def fig_subset_stability():
    s = pd.read_csv(F_KVAL)
    s = s[s.kind == "subsets"]
    ck = Checker("fig_subset_stability")
    ns = ["15", "30", "60", "90", "120", "all"]
    xs = [15, 30, 60, 90, 120, 138]
    src = [("shared", "Shared Rest + Simon", "-", "o"), ("rest", "Rest-only", (0, (5, 3)), "s"),
           ("simon", "Simon-only", (0, (1.5, 2.5)), "^")]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(SUBSET_W, 16 * CM), gridspec_kw={"wspace": 0.42})

    # left: K = 4, share of subsets whose 4th map is E/Central-like (D-like = 100 - this)
    for key, lab, ls, mk in src:
        g = s[(s.K == 4) & (s.source == key)].set_index("n").loc[ns]
        y = g.pct_E_like.to_numpy()
        for v, n in zip(y, ns):
            ck.add("kval", f"{v:.0f}", f"K4 {key} n={n} %E-like")
        a1.plot(xs, y, ls=ls, marker=mk, color="0.1", ms=20, mfc="white" if key != "shared" else "0.1", mew=3,
                lw=PT["line"] + 1, label=lab)
    a1.set_ylim(-5, 105); a1.set_yticks([0, 25, 50, 75, 100])
    a1.set_ylabel("E-like (% of subsets)")
    sec = a1.secondary_yaxis("right", functions=(lambda y: 100 - y, lambda y: 100 - y))
    sec.set_ylabel("D-like (%)", fontsize=PT["label"]); sec.tick_params(labelsize=PT["tick"])
    sec.set_yticks([0, 25, 50, 75, 100])
    a1.set_title("K = 4: which map is the 4th?", pad=12, loc="left")

    # right: K = 5, recovery |r| of D and E (median; band = IQR for shared maps)
    for key, lab, ls, mk in src:
        g = s[(s.K == 5) & (s.source == key)].set_index("n").loc[ns]
        for st in ("D", "E"):
            med = g[f"{st}_median"].to_numpy()
            for v, n in zip(med, ns):
                ck.add("kval", f"{v:.3f}", f"K5 {key} {st} n={n} median")
            if key == "shared":
                lo, hi = g[f"{st}_q25"].to_numpy(), g[f"{st}_q75"].to_numpy()
                for n, a, b in zip(ns[:-1], lo[:-1], hi[:-1]):
                    ck.add("kval", f"{a:.3f}", f"K5 {st} q25 n={n}"); ck.add("kval", f"{b:.3f}", f"K5 {st} q75 n={n}")
                a2.fill_between(xs, lo, hi, color=STATE[st], alpha=0.22, lw=0)
            a2.plot(xs, med, ls=ls, marker=mk, color=STATE[st], ms=18, mfc="white" if key != "shared" else STATE[st],
                    mew=3, lw=PT["line"] + 1)
    a2.axhline(0.9, color=GREY, lw=2, ls=(0, (4, 3)))
    a2.text(75, 0.902, "|r| = 0.9", ha="left", va="bottom", fontsize=PT["annot"], color=GREY)
    a2.set_ylim(0.84, 1.006)
    a2.set_ylabel("median |r| with K5")
    a2.set_title("K = 5: recovery of D and E", pad=12, loc="left")
    a2.legend(handles=[Patch(color=STATE[st], label=f"State {st}") for st in ("D", "E")],
              loc="lower right", frameon=False, fontsize=PT["annot"])
    # one legend for the three data sources, below both panels
    fig.legend(handles=[Line2D([], [], color="0.1", ls=ls, marker=mk, ms=16, mfc="white" if key != "shared" else "0.1",
                               mew=3, lw=PT["line"], label=lab) for key, lab, ls, mk in src],
               loc="lower center", bbox_to_anchor=(0.5, 0.075), ncol=3, frameon=False, fontsize=PT["annot"],
               handlelength=3.2, columnspacing=2.0)

    for ax in (a1, a2):
        ax.set_xticks(xs, ["15", "30", "60", "90", "120", "all"])
        ax.set_xlim(8, 145)
        ax.set_xlabel("Subjects per subset (n)")
    fig.text(0.5, 0.005, f"10 group-stratified subsets per n ({ck.add('kval', '1', 'one fit at all')} fit at n = all: "
            f"K4 {ck.add('kval', '138', 'K4 all')}, K5 {ck.add('kval', '139', 'K5 all')}); band = IQR (shared maps)",
            ha="center", va="bottom", fontsize=PT["annot"], color=GREY)
    fig.subplots_adjust(left=0.085, right=0.985, top=0.9, bottom=0.37)
    ck.run()
    save(fig, "fig_subset_stability", SUBSET_W)


# ================================================================== h. K progression: draft K4 (15) -> full K4 -> K5
def _templates(name):
    """Group templates (unit norm) and state names from results/templates/templates_<name>.fif."""
    from pycrostates.io import read_cluster
    m = read_cluster(ROOT / "results" / "templates" / f"templates_{name}.fif")
    T = np.asarray(m.cluster_centers_, float)
    return m, T / np.linalg.norm(T, axis=1, keepdims=True), list(m.cluster_names)


def fig_K_progression():
    """Three rows of maps in the K = 5 columns A-E: the 15-subject draft K = 4 has no E, the full-cohort
    K = 4 merges D into C, K = 5 has both. |r| = absolute spatial correlation with the K = 5 map of the column."""
    import mne
    from matplotlib.patches import Circle
    mne.set_log_level("ERROR")
    ck = Checker("fig_K_progression")
    m5, T5, n5 = _templates("K5")
    assert n5 == list("ABCDE"), n5
    rows = [("K4_draft", {"A": "A", "B": "B", "C": "C", "D": "D"}, "15", "Draft fit\n(15 people)\nK = 4"),
            ("K4", {"A": "A", "B": "B", "C": "C", "Central": "E"}, "138", "All people\n(138)\nK = 4"),
            ("K5", {s: s for s in "ABCDE"}, "139", "All people\n(139)\nK = 5")]

    fig = plt.figure(figsize=(HALF_W, 18 * CM))
    gs = fig.add_gridspec(3, 6, width_ratios=[1.25, 1, 1, 1, 1, 1], left=0.005, right=0.995, top=0.9, bottom=0.11,
                          hspace=0.62, wspace=0.1)
    for j, st in enumerate("ABCDE"):     # column headers = K = 5 states
        x = gs[0, j + 1].get_position(fig)
        fig.text((x.x0 + x.x1) / 2, 0.945, st, ha="center", va="center", fontsize=PT["title"] + 8,
                 fontweight="bold", color=STATE[st])
    for i, (name, col, n_subj, label) in enumerate(rows):
        m, T, names = _templates(name)
        assert m.info["ch_names"] == m5.info["ch_names"]
        R = np.abs(T @ T5.T)
        lab = fig.add_subplot(gs[i, 0]); lab.axis("off")
        ck.add("kval", n_subj, f"{name} subjects")
        lab.text(0.0, 0.5, label, ha="left", va="center", fontsize=PT["tick"], fontweight="bold", linespacing=1.15)
        for j, st in enumerate("ABCDE"):
            ax = fig.add_subplot(gs[i, j + 1])
            here = [n for n, c in col.items() if c == st]
            if not here:                 # empty cell: the state this fit does not have
                ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.axis("off")
                ax.add_patch(Circle((0.5, 0.5), 0.45, fill=False, ls=(0, (4, 3)), ec="0.6", lw=2.5))
                if st == "E":            # draft: no E; best draft match for K5 E
                    best = names[int(R[:, 4].argmax())]
                    v = ck.add("kval", f"{R[:, 4].max():.3f}", "draft best match for E")
                    txt, cap = "no E", f"best: {best} {v}"
                else:                    # full K4: no D, it is inside C
                    v = ck.add("kval", f"{R[names.index('C'), 3]:.3f}", "K4 C vs K5 D")
                    txt, cap = "no D", f"inside C ({v})"
                ax.text(0.5, 0.5, txt, ha="center", va="center", fontsize=PT["annot"] + 4, color="0.3", fontweight="bold")
                ax.text(0.5, -0.06, cap, transform=ax.transAxes, ha="center", va="top", fontsize=PT["annot"], color="0.25")
                continue
            k = names.index(here[0]); jj = "ABCDE".index(st)
            assert R[k].argmax() == jj, (name, here[0], R[k])       # the map is in the column it best matches
            mp = T[k] * np.sign(T[k] @ T5[jj])                       # polarity aligned to K = 5 (polarity is arbitrary)
            v = np.abs(mp).max()
            mne.viz.plot_topomap(mp, m5.info, axes=ax, show=False, cmap="RdBu_r", vlim=(-v, v), contours=4,
                                 sensors=False, outlines="head", sphere="auto")
            for ln in ax.lines:
                ln.set_linewidth(2.2)
            if name == "K5":
                continue
            cap = ck.add("kval", f"{R[k, jj]:.3f}", f"{name} {here[0]} vs K5 {st}")
            if here[0] == "Central":
                cap = f"Central {cap}"
            if name == "K4" and here[0] == "C":
                cap = f"{cap}; D " + ck.add("kval", f"{R[k, 3]:.3f}", "K4 C vs K5 D")
            ax.text(0.5, -0.06, cap, transform=ax.transAxes, ha="center", va="top", fontsize=PT["annot"],
                    color="0.25", fontweight="bold" if st in ("C", "D", "E") else "normal")
    fig.text(0.005, 0.005, "Numbers: |r| with the K = 5 map of the same column. Polarity aligned to K = 5.",
             ha="left", va="bottom", fontsize=PT["annot"], color=GREY)
    ck.run()
    save(fig, "fig_K_progression", HALF_W)


# ================================================================== i. K embedding: K = 4 row above K = 5 row; PCA, UMAP, t-SNE
def fig_K_embedding_stacked():
    """Per-subject maps the group clustering was fit on (in-sample), embedded with PCA, UMAP and t-SNE;
    K = 4 on top, K = 5 below (Dec 8: layout of template_analysis/figures/template_K{4,5}_embedding.png, stacked).
    Maps, label matching, polarity alignment, distance and embedding settings are those of
    template_analysis/code/template_cluster_separation.py; only the drawing is in the poster style."""
    import importlib.util
    from sklearn.decomposition import PCA
    from sklearn.manifold import TSNE
    spec = importlib.util.spec_from_file_location("tcs", ROOT / "template_analysis/code/template_cluster_separation.py")
    tcs = importlib.util.module_from_spec(spec); spec.loader.exec_module(tcs)
    ck = Checker("fig_K_embedding_stacked")
    fig = plt.figure(figsize=(HALF_W, 16 * CM))
    gs = fig.add_gridspec(2, 3, left=0.105, right=0.995, top=0.91, bottom=0.015, hspace=0.1, wspace=0.05)
    rng = np.random.default_rng(0)       # draw order only
    for row, k in enumerate((4, 5)):
        with np.errstate(all="ignore"):
            X, lab, T, names, _ = tcs.load_k(k)
            D = np.clip(1 - np.abs(X @ X.T), 0, None); np.fill_diagonal(D, 0)
            pca = PCA(n_components=2, random_state=tcs.SEED).fit(X)
            emb = {"PCA": pca.transform(X),
                   "UMAP": tcs.umap.UMAP(n_neighbors=15, min_dist=0.1, metric="precomputed",
                                         random_state=tcs.SEED).fit_transform(D),
                   "t-SNE": TSNE(n_components=2, metric="precomputed", init="random", perplexity=30,
                                 random_state=tcs.SEED).fit_transform(D)}
        cols = np.array([STATE["E" if names[i] == "Central" else names[i]] for i in lab])
        order = rng.permutation(len(lab))
        for i, st in enumerate(names):
            ck.add("kval", str(int((lab == i).sum())), f"K{k} {st} maps")
        lab_y = 0.5 * (gs[row, 0].get_position(fig).y0 + gs[row, 0].get_position(fig).y1)
        fig.text(0.005, lab_y + 0.03, f"K = {k}", ha="left", va="center", fontsize=PT["title"], fontweight="bold")
        fig.text(0.005, lab_y - 0.05, f"{ck.add('kval', str(len(lab)), f'K{k} maps')}\nmaps", ha="left", va="center",
                 fontsize=PT["annot"], color=GREY, linespacing=1.0)
        for c, (method, Y) in enumerate(emb.items()):
            ax = fig.add_subplot(gs[row, c])
            ax.scatter(Y[order, 0], Y[order, 1], s=12, c=cols[order], alpha=0.6, lw=0)
            ax.autoscale_view(); (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
            for i, st in enumerate(names):              # direct labels at each state's median, kept inside the panel
                txt = "C+D" if (k == 4 and st == "C") else ("Cen\n(E)" if st == "Central" else st)
                mx, my = np.median(Y[lab == i], axis=0)
                mx = np.clip(mx, x0 + 0.1 * (x1 - x0), x1 - 0.1 * (x1 - x0))
                my = np.clip(my, y0 + 0.16 * (y1 - y0), y1 - 0.16 * (y1 - y0))
                ax.text(mx, my, txt, ha="center", va="center", fontsize=PT["annot"] + 2,
                        fontweight="bold", color=STATE["E" if st == "Central" else st], linespacing=0.9,
                        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.8))
            # PC variance (results_summary.md) is not drawn: it covered data points and is not needed to read the figure
            if row == 0:
                ax.set_title(method, fontsize=PT["title"] - 2, pad=8)
            ax.set_xticks([]); ax.set_yticks([])
            for sp in ax.spines.values():
                sp.set_visible(True); sp.set_linewidth(1.5); sp.set_color("0.6")
    ck.run()
    save(fig, "fig_K_embedding_stacked", HALF_W)

FIGURES = [fig_templates, fig_subject_flow, fig_E_across_tasks, fig_conflict_N2_by_group,
           fig_conflict_timecourse_pooled, fig_prediction, fig_model_comparison, fig_subset_stability,
           fig_K_progression, fig_K_embedding_stacked]

if __name__ == "__main__":
    # optional: figure names to make only those, e.g. `poster_figures.py fig_subset_stability`
    want = sys.argv[1:]
    for f in FIGURES:
        if not want or f.__name__ in want:
            f()
    print(f"All figures written to {OUT.relative_to(ROOT)}")
