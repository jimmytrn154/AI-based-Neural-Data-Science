"""Subset stability of the group templates (K = 4 and K = 5) and the K = 4 "D vs Central" switch.

Uses the per-subject maps the official group clustering was fit on (``fitted_data`` of
results/templates/templates_K{4,5}{,_rest,_simon}.fif; one block of K maps per subject, in
fit order = sorted Rest-vs-Simon subjects minus the K's dropped subjects; order verified by
refitting individual maps, |r| = 1.0). Nothing is refit at the individual level.

For n in {15, 30, 60, 90, 120}: 10 random subject subsets per n, stratified by group
(PD / Control, largest-remainder allocation), drawn once with one RNG seeded by config
``random_seed`` from the 138 subjects common to the K = 4 and K = 5 fits; the same subsets
are used for every K and data source. n = all: the full fit set of that K (K4 138, K5 139),
one subset (= the official fit; deterministic).

Per subset, K and data source (shared Rest+Simon maps, Rest-only maps, Simon-only maps), a
group-level modified k-means with the official settings (``ms.make_kmeans``: n_init 100,
max_iter 300, random_state = random_seed) on the subset's individual maps; then
  K = 4: Hungarian match (|r|) of the 4 maps to official K5 A, B, C; the leftover ("4th")
         map is "D-like" if |r| with K5 D > |r| with K5 E, else "E/Central-like". Also |r| of
         the C-matched map with K5 C and with K5 D (does C absorb D?).
  K = 5: Hungarian match (|r|) to the official K5 A-E; |r| per state.
|r| is polarity-invariant (maps mean-centred, unit-norm).

Run from the repo root (about 4-5 min):
    .venv/bin/python scripts/k_validation_subset_stability.py
Outputs: results/k_validation/subset_stability.csv (one row per subset x K x source) and
         results/k_validation/subset_stability_summary.csv (per K x source x n, plus reference rows).
"""
from __future__ import annotations

import json
import logging
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
logging.getLogger("mne").setLevel(logging.ERROR)

from pycrostates.io import ChData, read_cluster  # noqa: E402
from src import io as pio, microstates as ms, preprocess as pp  # noqa: E402

NS = (15, 30, 60, 90, 120)
REPS = 10
SOURCES = {"shared": "", "rest": "_rest", "simon": "_simon"}
STATES5 = ["A", "B", "C", "D", "E"]
RECOVER = 0.9


def unit(X):
    """Rows = maps -> mean-centred, unit-norm rows (dot product = Pearson r)."""
    X = np.asarray(X, float)
    X = X - X.mean(axis=1, keepdims=True)
    return X / np.linalg.norm(X, axis=1, keepdims=True)


def absr(X, Y):
    return np.abs(unit(X) @ unit(Y).T)


def group(sid):
    return "PD" if sid.startswith("sub-P") else "Control"


def draw_subsets(pool, rng):
    """10 group-stratified subsets per n (largest-remainder allocation), in a fixed order."""
    ids = {g: np.array(sorted(s for s in pool if group(s) == g)) for g in ("Control", "PD")}
    share = {g: len(v) / len(pool) for g, v in ids.items()}
    out = []
    for n in NS:
        raw = {g: n * share[g] for g in ids}
        alloc = {g: int(np.floor(raw[g])) for g in ids}
        for g in sorted(ids, key=lambda g: raw[g] - alloc[g], reverse=True)[: n - sum(alloc.values())]:
            alloc[g] += 1
        for rep in range(REPS):
            picked = []
            for g in ("Control", "PD"):
                picked.extend(rng.choice(ids[g], size=alloc[g], replace=False))
            out.append((str(n), rep, sorted(picked)))
    return out


def main():
    t0 = time.time()
    cfg = pio.load_config()
    summary = json.loads(pio.results_dir(cfg, "templates", "summary.json").read_text())
    rest, _ = pp.select_subjects("Rest", cfg)
    simon, _ = pp.select_subjects("Simon", cfg)
    both = sorted(pp.select_rest_vs_simon(rest, simon, cfg))
    fit_ids = {k: [s for s in both if s not in summary["K"][str(k)]["dropped"]] for k in (4, 5)}
    common = sorted(set(fit_ids[4]) & set(fit_ids[5]))

    k5 = read_cluster(ms.templates_path(5, cfg))
    assert list(k5.cluster_names) == STATES5
    T5 = np.asarray(k5.cluster_centers_, float)
    info = k5.info

    rng = np.random.default_rng(cfg["random_seed"])
    subsets = draw_subsets(common, rng)

    # individual maps per subject, per K and source: {sid: (K, 64)}
    maps = {}
    for k in (4, 5):
        for src, suf in SOURCES.items():
            F = np.asarray(read_cluster(ms.templates_path(k, cfg, suf)).fitted_data, float)
            assert F.shape[1] == k * len(fit_ids[k]), (k, src, F.shape)
            maps[k, src] = {sid: F[:, i * k:(i + 1) * k].T for i, sid in enumerate(fit_ids[k])}

    rows = []
    for k in (4, 5):
        runs = subsets + [("all", 0, fit_ids[k])]
        for src in SOURCES:
            for n_lab, rep, ids in runs:
                X = np.vstack([maps[k, src][s] for s in ids]).T          # (64, k * n)
                km = ms.make_kmeans(k, cfg)
                km.fit(ChData(X, info), n_jobs=os.cpu_count(), verbose="error")
                C = np.asarray(km.cluster_centers_, float)
                row = dict(K=k, source=src, n=n_lab, rep=rep, n_subjects=len(ids),
                           n_PD=sum(group(s) == "PD" for s in ids),
                           n_Control=sum(group(s) == "Control" for s in ids),
                           subjects=";".join(ids))
                if k == 4:
                    R = absr(C, T5[:3])                                    # 4 maps x K5 A, B, C
                    r_idx, c_idx = linear_sum_assignment(-R)
                    fourth = (set(range(4)) - set(r_idx)).pop()
                    for ri, ci in zip(r_idx, c_idx):
                        row[f"r_{STATES5[ci]}"] = R[ri, ci]
                    c_map = r_idx[list(c_idx).index(2)]
                    r4 = absr(C[[fourth]], T5)[0]
                    row.update(fourth_r_K5D=r4[3], fourth_r_K5E=r4[4],
                               fourth_class="D-like" if r4[3] > r4[4] else "E-like",
                               C_r_K5C=absr(C[[c_map]], T5[[2]])[0, 0],
                               C_r_K5D=absr(C[[c_map]], T5[[3]])[0, 0])
                else:
                    R = absr(C, T5)
                    r_idx, c_idx = linear_sum_assignment(-R)
                    for ri, ci in zip(r_idx, c_idx):
                        row[f"r_{STATES5[ci]}"] = R[ri, ci]
                rows.append(row)
            print(f"K = {k}, {src}: {len(runs)} fits done ({time.time() - t0:.0f} s)", flush=True)

    df = pd.DataFrame(rows)
    out = pio.results_dir(cfg, "k_validation")
    Path(out).mkdir(parents=True, exist_ok=True)
    cols = ["K", "source", "n", "rep", "n_subjects", "n_PD", "n_Control",
            "r_A", "r_B", "r_C", "r_D", "r_E",
            "fourth_r_K5D", "fourth_r_K5E", "fourth_class", "C_r_K5C", "C_r_K5D", "subjects"]
    df[cols].round(4).to_csv(Path(out) / "subset_stability.csv", index=False)

    # ---------------------------------------------------------------- summary
    summ = []
    order = {n: i for i, n in enumerate([str(n) for n in NS] + ["all"])}
    for (k, src, n_lab), g in df.groupby(["K", "source", "n"], sort=False):
        s = dict(kind="subsets", K=k, source=src, n=n_lab, n_subsets=len(g),
                 n_subjects=int(g.n_subjects.iloc[0]))
        if k == 4:
            s.update(pct_D_like=100 * (g.fourth_class == "D-like").mean(),
                     pct_E_like=100 * (g.fourth_class == "E-like").mean(),
                     fourth_r_K5D_median=g.fourth_r_K5D.median(),
                     fourth_r_K5E_median=g.fourth_r_K5E.median(),
                     C_r_K5C_median=g.C_r_K5C.median(), C_r_K5D_median=g.C_r_K5D.median())
        else:
            for st in STATES5:
                v = g[f"r_{st}"]
                s.update({f"{st}_median": v.median(), f"{st}_q25": v.quantile(0.25),
                          f"{st}_q75": v.quantile(0.75), f"{st}_pct_ge_{RECOVER}": 100 * (v >= RECOVER).mean()})
        summ.append(s)
    summ.sort(key=lambda s: (s["K"], list(SOURCES).index(s["source"]), order[s["n"]]))

    # reference maps vs official K5 D and E
    def ref(name, file_k, suf, label):
        c = read_cluster(ms.templates_path(file_k, cfg, suf))
        m = np.asarray(c.cluster_centers_, float)[list(c.cluster_names).index(label)]
        r = absr(m[None], T5)[0]
        return dict(kind="reference", source=name, K=file_k, r_K5D=r[3], r_K5E=r[4])
    summ += [ref("K4_draft (15 subjects) map D", 4, "_draft", "D"),
             ref("K4 official map Central", 4, "", "Central"),
             ref("K4 Rest-only 4th map (stored label Central)", 4, "_rest", "Central"),
             ref("K4 Simon-only 4th map (stored label Central)", 4, "_simon", "Central")]
    pd.DataFrame(summ).round(4).to_csv(Path(out) / "subset_stability_summary.csv", index=False)
    print(f"Wrote {Path(out).relative_to(ROOT)}/subset_stability{{,_summary}}.csv; "
          f"{len(df)} fits, total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
