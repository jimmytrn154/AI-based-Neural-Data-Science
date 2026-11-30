"""P2.7 figure for the final deck: do the results survive blink checks?

Reads only committed tables; no new analysis. Run from the repo root:
``python notebooks/chuong_p2_7_figure.py``

(a) Simon - Rest coverage change for A, C, E, primary vs blink-cleaned Rest (N = 139;
    mean and 95% bootstrap CI, 2000 resamples, config random_seed).
(b) Per set of tests, how many keep the same sign and the same side of FDR q = 0.05.
(c) The conflict-contrast results (P2-B7, P2-B8) that are significant in either run:
    FDR q, primary -> without the 9 Simon recordings that had no eye component removed.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
cfg = yaml.safe_load(open(ROOT / "config.yaml"))
FEAT = ROOT / cfg["paths"]["results"] / "features"
FIG = ROOT / cfg["paths"]["results"] / "figures"
GREY, BLUE, RED = "#8a8a8a", "#3b6fb6", "#c0504d"
N_BOOT = 2000

# (a) coverage change, from the two coverage tables
prim = pd.read_csv(FEAT / "microstates_task.csv")
clean = pd.read_csv(FEAT / "microstates_rest_blinkclean.csv")
STATES = ["A", "C", "E"]
rest_cols = [f"rest_cov_{s}" for s in "ABCDE"]
d = prim.drop(columns=rest_cols).merge(clean[["subject_id"] + rest_cols], on="subject_id", how="inner")
cols = [f"{t}_cov_{s}" for t in ("rest", "simon") for s in "ABCDE"]
base = prim.dropna(subset=cols)
base = base.merge(clean[["subject_id"] + rest_cols].add_suffix("_clean").rename(columns={"subject_id_clean": "subject_id"}),
                  on="subject_id", how="inner").dropna(subset=[f"{c}_clean" for c in rest_cols])
n = len(base)
assert n == 139, n


def boot(x, rng):
    m = [rng.choice(x, size=len(x), replace=True).mean() for _ in range(N_BOOT)]
    return x.mean(), *np.percentile(m, [2.5, 97.5])


rng = np.random.default_rng(cfg["random_seed"])
cov = {}
for s in STATES:
    cov[(s, "primary")] = boot((base[f"simon_cov_{s}"] - base[f"rest_cov_{s}"]).to_numpy(), rng)
    cov[(s, "clean")] = boot((base[f"simon_cov_{s}"] - base[f"rest_cov_{s}_clean"]).to_numpy(), rng)

# (b), (c) from the P2.7 table
t = pd.read_csv(FEAT / "p2_7_blink_sensitivity.csv")
order = [("RQ1 mixed model", "RQ1 mixed models\n(group terms)"), ("RQ3 (B6)", "RQ3 group models\nand correlations"),
         ("P2-B7", "P2-B7"), ("P2-B8", "P2-B8")]
checks = {"RQ1 mixed model": "blink-cleaned Rest", "RQ3 (B6)": "blink-cleaned Rest",
          "P2-B7": "9 recordings excluded", "P2-B8": "9 recordings excluded"}

fig, ax = plt.subplots(1, 3, figsize=(16, 5), gridspec_kw={"width_ratios": [1, 1.05, 1.5]})

# (a)
a = ax[0]
for i, s in enumerate(STATES):
    for off, kind, c, lab in ((-0.17, "primary", GREY, "Primary Rest"), (0.17, "clean", BLUE, "Blink-cleaned Rest")):
        m, lo, hi = cov[(s, kind)]
        a.errorbar(i + off, m, yerr=[[m - lo], [hi - m]], fmt="o", color=c, capsize=4, ms=7, label=lab if i == 0 else None)
        a.annotate(f"{m:+.2f}", (i + off, hi), xytext=(0, 4) if m >= 0 else (0, 4), textcoords="offset points",
                   ha="center", fontsize=8, color=c)
a.axhline(0, color="k", lw=0.8)
a.set_xticks(range(len(STATES)), STATES)
a.set_xlim(-0.6, len(STATES) - 0.4)
a.set_ylabel("Simon − Rest coverage (points)")
a.set_title(f"(a) Rest → Simon change (N = {n})")
a.set_ylim(-6, 5)
a.legend(fontsize=8, loc="lower left", frameon=False)

# (b)
b = ax[1]
rows = []
for src, lab in order:
    x = t[t.source == src]
    rows.append((lab, int(x.holds.sum()), len(x)))
y = np.arange(len(rows))[::-1]
for yi, (lab, h, tot) in zip(y, rows):
    b.barh(yi, 100 * h / tot, color=BLUE, height=0.55)
    if tot > h:
        b.barh(yi, 100 * (tot - h) / tot, left=100 * h / tot, color=RED, height=0.55)
    b.text(102, yi, f"{h} of {tot}", va="center", fontsize=9)
b.set_yticks(y, [r[0] for r in rows])
b.set_xlim(0, 125)
b.set_xticks([0, 25, 50, 75, 100])
b.set_xlabel("% of tests with the same sign and same side of q = 0.05")
b.set_title("(b) Results that hold")
b.text(0.0, -0.17, "blue: holds   red: changes. RQ1/RQ3 failures are sign\nflips of null estimates (p ≥ 0.82)",
       transform=b.transAxes, ha="left", va="top", fontsize=8, color="#444")
for s in ("top", "right"):
    b.spines[s].set_visible(False)

# (c)
c = ax[2]
labels = {
    "n2 | M2_OLS_diff_by_group | (E - C) x group [PD - Control]": "P2-B7  N2: (E−C), PD vs control",
    "theta | M1_OLS_subjectFE | state E - C": "P2-B7  theta: E − C",
    "group_6 | adjusted_group | n2 | - | delta_C": "P2-B8  N2 Δ(C), PD − control",
    "interaction_3 | group_window_interaction | theta_minus_n2 | - | delta_C": "P2-B8  C group × window",
    "vs_zero_12 | unadjusted_vs_zero | n2 | Control | delta_C": "P2-B8  N2 Δ(C), controls vs 0",
    "vs_zero_12 | unadjusted_vs_zero | theta | Control | delta_E": "P2-B8  theta Δ(E), controls vs 0",
    "group_6 | adjusted_group | n2 | - | D_E_minus_C": "P2-B8  N2 D, PD − control",
    "group_6 | adjusted_group | theta | - | delta_E": "P2-B8  theta Δ(E), PD − control",
    "vs_zero_12 | unadjusted_vs_zero | n2 | Control | D_E_minus_C": "P2-B8  N2 D, controls vs 0",
}
x = t[t.source.isin(["P2-B7", "P2-B8"]) & ((t.q_primary < 0.05) | (t.q_check < 0.05))].copy()
assert set(x.test) == set(labels), set(x.test) ^ set(labels)
x["label"] = x.test.map(labels)
x = x.sort_values(["holds", "q_primary"], ascending=[False, True]).reset_index(drop=True)
yy = np.arange(len(x))[::-1]
for yi, (_, r) in zip(yy, x.iterrows()):
    col = BLUE if r.holds else RED
    c.plot([r.q_primary, r.q_check], [yi, yi], color=col, lw=2, zorder=1)
    c.scatter(r.q_primary, yi, color=GREY, s=55, zorder=2)
    c.scatter(r.q_check, yi, color=col, s=55, zorder=2)
c.axvline(0.05, color="k", ls="--", lw=1)
c.text(0.05, len(x) - 0.35, " q = 0.05", fontsize=8, va="bottom")
c.set_xscale("log")
c.set_xlim(0.0015, 0.12)
c.set_ylim(-0.7, len(x) - 0.2)
c.set_yticks(yy, x.label)
c.set_xlabel("FDR q (log scale)")
c.set_title("(c) Conflict contrasts: FDR q")
c.scatter([], [], color=GREY, s=40, label="Primary")
c.scatter([], [], color=BLUE, s=40, label="Without the 9, holds")
c.scatter([], [], color=RED, s=40, label="Without the 9, q ≥ 0.05")
c.legend(fontsize=8, loc="lower left", frameon=False)
for s in ("top", "right"):
    c.spines[s].set_visible(False)

fig.suptitle("P2.7 blink sensitivity: the E increase and the main group results do not depend on blinks", fontsize=12)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(FIG / "chuong_p2_7_blink_sensitivity.png", dpi=200)

for (s, kind), v in cov.items():
    print(s, kind, np.round(v, 2))
