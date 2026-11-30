"""P2.4 Step 5: constrained segment-shuffle surrogate tests for C->E and E->C microstate transitions.

Counting (reproduces data/conflict_transition_probabilities.csv exactly, edge by edge): within one trial and window, samples with
time_ms in [lo, hi] (N2 200-350 -> 200..348 ms, 38 samples; theta 400-750 -> 400..748 ms, 88 samples); segments are clipped at the
window edges; a transition is a change between two adjacent labelled samples; unlabelled samples (-1) break the sequence, so the
labelled pieces on either side ('chunks') are never connected. No transition crosses trials, conditions, subjects or windows.

Null model (constrained segment shuffle): within every chunk, the order of its segments is permuted uniformly over all orderings in
which no two adjacent segments share a label. Preserved: the chunk's multiset of segment labels, each segment's duration (durations
travel with their segment), the number of segments and therefore the number of transitions, chunk/trial boundaries and the position
of unlabelled samples. Destroyed: which state follows which (order), including any stimulus-locked ordering. An unconstrained shuffle
would merge equal neighbours and change segment counts, so it is not used. Because chunks hold <= 8 segments, the null distribution
of (#C->E, #E->C) is computed exactly per segment composition by enumeration; surrogate realizations of the subject totals are drawn
from these exact distributions (a sum of k iid trials with one composition = multinomial over its outcomes), which is equivalent to
shuffling every trial independently (checked against literal shuffling at run time).

Statistics per subject x condition x window (N = transitions, fixed under the null):
  observed_share = O/N, expected_share = E_null/N, excess_share = (O - E_null)/N for C->E and E->C; asymmetry_share = (O_CE - O_EC)/N
  (null expectation exactly 0: sequence reversal maps admissible orders onto admissible orders and swaps the two directions).
Inference (unit = subject):
  surrogate_population: mean subject excess vs the surrogate null of that mean (sharp null: every subject's order is exchangeable);
  subject_t: one-sample t of subject excess across subjects (random effects, generalization); group_difference: excess ~ PD + age +
  male, OLS HC3 (as B8). BH-FDR within each family. The Incongruent - Congruent contrast of excess_share is NOT re-tested here:
  it is P2.3's primary family (sign-flip max-T, p2_3_primary_tests.csv).
P2.3 equivalence: this null is the one used by P2.3 (run_p2_3.py: exact expectation over valid orders of each run block); observed
  counts, exact expected counts, shares, QC counts and subject excess shares are checked against the P2.3 tables when present.
Inputs : data/p2_3_trial_label_sequences.csv (or --labels), data/p2_4_fixed_subjects.csv; verification only (optional):
         P2.3 tables p2_3_transition_details.csv, p2_3_subject_qc.csv, p2_3_ce_transitions.csv in data/ (or --p23-dir),
         data/conflict_transition_probabilities.csv
Outputs: results/P2_4/p2_4_transition_surrogate.csv, figures/P2_4/bohyeon_p2_4_transition_surrogate.png
Run    : python src/P2_4_transition_surrogate.py [--n-surr 10000] [--seed 42] [--labels PATH]
"""
from __future__ import annotations

import argparse, time
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parent.parent
RES, FIG = ROOT / "results" / "P2_4", ROOT / "figures" / "P2_4"
DATA = ROOT / "data"
LABELS = DATA / "p2_3_trial_label_sequences.csv"
FIXED, REF = DATA / "p2_4_fixed_subjects.csv", DATA / "conflict_transition_probabilities.csv"
P23_DIR = DATA
OUT_CSV, OUT_FIG = RES / "p2_4_transition_surrogate.csv", FIG / "bohyeon_p2_4_transition_surrogate.png"
STATES = "ABCDE"; C, E = STATES.index("C"), STATES.index("E")
WINDOWS = {"n2": (200, 350), "theta": (400, 750)}
CONDS, POPS, MEASURES = ("congruent", "incongruent"), ("All", "PD", "Control"), ("C->E", "E->C", "asymmetry")
ALPHA = 0.05
WIN_LABEL = {"n2": "N2 (200–350 ms)", "theta": "Theta (400–750 ms)"}


# ------------------------------------------------------------------ data
def load_labels(path: Path):
    t0 = time.time()
    d = pd.read_csv(path, dtype={"subject_id": "category", "trial": "int32", "sample": "int32", "time_ms": "int16", "label": "string", "condition": "category", "accuracy": "float32", "rt_ms": "float32"})
    need = {"subject_id", "trial", "sample", "time_ms", "label", "condition", "accuracy", "rt_ms"}
    if need - set(d.columns): raise ValueError(f"label file lacks {need - set(d.columns)}")
    d = d.sort_values(["subject_id", "trial", "sample"], kind="stable")
    sizes = d.groupby(["subject_id", "trial"], observed=True).size()
    if sizes.nunique() != 1: raise ValueError("trials differ in number of samples")
    ns = int(sizes.iloc[0]); tm = d.time_ms.to_numpy().reshape(-1, ns)
    if not (tm == tm[0]).all() or not (np.diff(tm[0]) > 0).all(): raise ValueError("time grid differs between trials or is not increasing")
    if d.duplicated(["subject_id", "trial", "sample"]).any(): raise ValueError("duplicate samples")
    code = {s: i for i, s in enumerate(STATES)} | {"-1": -1}
    bad = set(d.label.unique()) - set(code)
    if bad: raise ValueError(f"unexpected labels {bad}")
    lab = d.label.map(code).to_numpy(np.int8).reshape(-1, ns)
    per = d.iloc[::ns][["subject_id", "trial", "condition", "accuracy", "rt_ms"]].reset_index(drop=True)
    const = d.groupby(["subject_id", "trial"], observed=True)[["condition", "accuracy"]].nunique()
    if (const > 1).any().any(): raise ValueError("condition/accuracy not constant within a trial")
    per["subject_id"], per["condition"] = per.subject_id.astype(str), per.condition.astype(str).str.lower()
    print(f"[data] {path.name}: {len(d):,} rows, {per.subject_id.nunique()} subjects, {len(per):,} trials x {ns} samples "
          f"({tm[0, 0]}..{tm[0, -1]} ms, step {np.diff(tm[0])[0]} ms), unlabelled samples {(lab < 0).sum():,}; load {time.time() - t0:.1f}s")
    print(f"[data] accuracy values: {per.accuracy.value_counts().to_dict()} -> the file already contains correct trials only; no further trial exclusion applied")
    return lab, tm[0], per


def chunks(row: np.ndarray):
    """Split a window's label row at unlabelled samples; return segment label lists."""
    out, cur = [], []
    for x in row:
        if x < 0:
            if cur: out.append(cur); cur = []
        else: cur.append(int(x))
    if cur: out.append(cur)
    return [[c[0]] + [c[i] for i in range(1, len(c)) if c[i] != c[i - 1]] for c in out]


def ce_ec(seg) -> tuple[int, int]:
    return sum(a == C and b == E for a, b in zip(seg, seg[1:])), sum(a == E and b == C for a, b in zip(seg, seg[1:]))


# ------------------------------------------------------------------ exact null per composition
@lru_cache(maxsize=None)
def null_dist(comp: tuple) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Exact distribution of (#C->E, #E->C) over all admissible orderings (no equal neighbours) of a segment composition."""
    counts: Counter = Counter()
    def rec(rem, last, ce, ec):
        if not any(rem): counts[(ce, ec)] += 1; return
        for s in range(5):
            if rem[s] and s != last:
                r = list(rem); r[s] -= 1
                rec(tuple(r), s, ce + (last == C and s == E), ec + (last == E and s == C))
    rec(comp, -1, 0, 0)
    if not counts: raise ValueError(f"composition {comp} has no admissible ordering")
    k = np.array(list(counts)); w = np.array(list(counts.values()), float)
    return k[:, 0], k[:, 1], w / w.sum()


def literal_shuffle_check(segs: list, rng, n_trials=1500, n_shuffle=200) -> tuple[float, float, int]:
    """z = (MC mean - exact mean)/MC SE of #C->E from literally shuffling real segments (rejecting equal neighbours); returns mean, SD, n."""
    idx = rng.choice(len(segs), min(n_trials, len(segs)), replace=False); diffs = []
    for i in idx:
        seg = np.array(segs[i]); 
        if len(seg) < 2: continue
        vals = []
        while len(vals) < n_shuffle:
            p = rng.permutation(seg)
            if (p[1:] != p[:-1]).all(): vals.append(ce_ec(list(p))[0])
        ce, _, pr = null_dist(tuple(np.bincount(seg, minlength=5)))
        sd = np.sqrt(((ce - (ce * pr).sum()) ** 2 * pr).sum() / n_shuffle)
        if sd > 0: diffs.append((np.mean(vals) - (ce * pr).sum()) / sd)
    return float(np.mean(diffs)), float(np.std(diffs, ddof=1)), len(diffs)


# ------------------------------------------------------------------ per-window processing
def window_tables(lab, tm, per, subj_index, window):
    lo, hi = WINDOWS[window]; L = lab[:, (tm >= lo) & (tm <= hi)]
    rows, segs_all = [], []
    for i in range(len(L)):
        si = subj_index.get(per.subject_id.iat[i])
        if si is None: continue
        for seg in chunks(L[i]):
            o_ce, o_ec = ce_ec(seg); segs_all.append(seg)
            rows.append((i, si, CONDS.index(per.condition.iat[i]), tuple(np.bincount(seg, minlength=5)), len(seg) - 1, o_ce, o_ec))
    t = pd.DataFrame(rows, columns=["trial_row", "s", "c", "comp", "n_trans", "o_ce", "o_ec"])
    return t, segs_all, int(L.shape[1])


def surrogate_totals(t: pd.DataFrame, n_subj: int, n_surr: int, rng):
    """Exact null means/variances and n_surr surrogate realizations of subject totals (shape n_subj x 2 x n_surr)."""
    S_ce, S_ec = np.zeros((n_subj, 2, n_surr), np.float32), np.zeros((n_subj, 2, n_surr), np.float32)
    E_ce, E_ec, V_ce, V_ec = (np.zeros((n_subj, 2)) for _ in range(4))
    cells = t.groupby(["s", "c", "comp"], sort=True).size()
    for (s, c, comp), k in cells.items():
        if comp[C] == 0 or comp[E] == 0: continue                    # no C or no E: both counts are 0 in every ordering
        ce, ec, p = null_dist(comp)
        m_ce, m_ec = (ce * p).sum(), (ec * p).sum()
        E_ce[s, c] += k * m_ce; E_ec[s, c] += k * m_ec
        V_ce[s, c] += k * ((ce - m_ce) ** 2 * p).sum(); V_ec[s, c] += k * ((ec - m_ec) ** 2 * p).sum()
        if len(p) == 1: S_ce[s, c] += k * ce[0]; S_ec[s, c] += k * ec[0]; continue
        draws = rng.multinomial(k, p, size=n_surr)                    # (n_surr x outcomes): k iid shuffled trials
        S_ce[s, c] += draws @ ce; S_ec[s, c] += draws @ ec
    return S_ce, S_ec, E_ce, E_ec, V_ce, V_ec


def verify_p23(sub: pd.DataFrame, p23_dir: Path | None) -> None:
    """Compare subject-level observed/expected counts, shares and QC counts with the P2.3 output tables."""
    if p23_dir is None: print("[P2.3] P2.3 tables not found; direct comparison skipped"); return
    det, qc, ce = (p23_dir / f for f in ("p2_3_transition_details.csv", "p2_3_subject_qc.csv", "p2_3_ce_transitions.csv"))
    key = ["subject_id", "condition", "window"]; m = sub.copy()
    if det.exists():
        d = pd.read_csv(det).assign(condition=lambda x: x.condition.str.lower())
        for k, (f, t) in {"CE": ("C", "E"), "EC": ("E", "C")}.items():
            j = d[(d.from_state == f) & (d.to_state == t)].merge(m, on=key)
            print(f"[P2.3] {f}->{t}: {len(j)} subject-condition-windows matched | observed_count equal {(j.observed_count == j[f'obs_{k}']).all()} | "
                  f"total_transitions equal {(j.total_transitions == j.n_transitions).all()} | max |exact_expected_count diff| {np.abs(j.exact_expected_count - j[f'exp_{k}']).max():.1e} | "
                  f"max |excess_share diff| {np.abs(j.excess_share - j[f'excess_share_{k}']).max():.1e}")
        print(f"[P2.3] subjects in P2.3 but not analysed here (outside fixed sample): {sorted(set(d.subject_id) - set(m.subject_id))}")
    if qc.exists():
        j = pd.read_csv(qc).assign(condition=lambda x: x.condition.str.lower()).merge(m, on=key)
        print(f"[P2.3] subject QC: n_trials equal {(j.n_trials_x == j.n_trials_y).all()}, total_transitions equal {(j.total_transitions == j.n_transitions).all()}, "
              f"window bounds {sorted(set(zip(j.window, j.actual_start_ms, j.actual_end_ms, j.samples_per_trial)))}")
    if ce.exists():
        c = pd.read_csv(ce).set_index("subject_id"); diffs = []
        for (w, cn), g in m.groupby(["window", "condition"]):
            cc = "con" if cn == "congruent" else "inc"; g = g.set_index("subject_id")
            for col, src in ((f"simon_{w}_{cc}_excess_share_C_to_E", "excess_share_CE"), (f"simon_{w}_{cc}_excess_share_E_to_C", "excess_share_EC"), (f"simon_{w}_{cc}_net_C_to_E_share", "asymmetry_share")):
                if col in c: diffs.append(np.nanmax(np.abs(c[col].reindex(g.index) - g[src])))
        print(f"[P2.3] p2_3_ce_transitions.csv: max |diff| of excess_share C->E, E->C and net_C_to_E_share (= asymmetry_share): {max(diffs):.1e}")


def plus_one(null_abs, obs_abs):
    return (1 + (null_abs >= obs_abs - 1e-12).sum(axis=-1)) / (null_abs.shape[-1] + 1)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n-surr", type=int, default=10000); ap.add_argument("--seed", type=int, default=42); ap.add_argument("--labels", type=Path, default=None); ap.add_argument("--p23-dir", type=Path, default=None)
    a = ap.parse_args(); FIG.mkdir(parents=True, exist_ok=True)
    path = a.labels or LABELS
    if not path.exists(): raise FileNotFoundError(f"{path} not found")
    lab, tm, per = load_labels(path)
    fixed = pd.read_csv(FIXED).sort_values("subject_id").reset_index(drop=True)
    if not fixed.subject_id.is_unique: raise ValueError("duplicate IDs in fixed sample")
    in_data = set(per.subject_id)
    print(f"[sample] fixed P2.4 sample: {len(fixed)} (PD {int((fixed.group == 'PD').sum())}, Control {int((fixed.group == 'Control').sum())}); "
          f"in label file but not in fixed sample: {sorted(in_data - set(fixed.subject_id))}; fixed but missing from label file: {sorted(set(fixed.subject_id) - in_data)}")
    fixed = fixed[fixed.subject_id.isin(in_data)].reset_index(drop=True); subj_index = {s: i for i, s in enumerate(fixed.subject_id)}; n_subj = len(fixed)
    tr = per[per.subject_id.isin(subj_index)]
    print(f"[sample] trials used: {len(tr):,} (congruent {int((tr.condition == 'congruent').sum()):,}, incongruent {int((tr.condition == 'incongruent').sum()):,}); "
          f"trials per subject-condition: min {tr.groupby(['subject_id', 'condition']).size().min()}, median {int(tr.groupby(['subject_id', 'condition']).size().median())}")
    rng = np.random.default_rng(a.seed); ref = pd.read_csv(REF, encoding="utf-8-sig") if REF.exists() else None
    subj_rows, nulls = [], {}
    for w in WINDOWS:
        t, segs, n_samp = window_tables(lab, tm, per, subj_index, w)
        print(f"\n[{w}] {n_samp} samples/trial; chunks {len(t):,} from {t.trial_row.nunique():,} trials (trials split by unlabelled samples: {int((t.trial_row.value_counts() > 1).sum())}); "
              f"segments/chunk mean {t.n_trans.mean() + 1:.2f}, max {t.n_trans.max() + 1}; distinct compositions {t.comp.nunique()}")
        agg = t.groupby(["s", "c"])[["n_trans", "o_ce", "o_ec"]].sum()
        if ref is not None:  # reproduce observed counts
            r = ref[(ref.window == w)].assign(condition=lambda x: x.condition.str.lower())
            r = r[r.subject_id.isin(subj_index)]
            key = lambda df: df.set_index(["subject_id", "condition"])
            tot = key(r[r.from_state != r.to_state].groupby(["subject_id", "condition"], as_index=False).n_transitions.sum()).n_transitions
            rce = key(r[(r.from_state == "C") & (r.to_state == "E")]).n_transitions; rec_ = key(r[(r.from_state == "E") & (r.to_state == "C")]).n_transitions
            mine = agg.rename(index=lambda s: fixed.subject_id.iat[s], level=0).rename(index=lambda c: CONDS[c], level=1); mine.index.names = ["subject_id", "condition"]
            ok = all((mine[col].reindex(ref_s.index) == ref_s).all() for col, ref_s in (("n_trans", tot), ("o_ce", rce), ("o_ec", rec_)))
            print(f"[{w}] observed transitions reproduce conflict_transition_probabilities.csv (total, C->E, E->C; {len(tot)} subject-conditions): {ok}")
        two = t[(t.n_trans == 1) & (t.o_ce + t.o_ec > 0)]
        print(f"[{w}] observed C->E {int(agg.o_ce.sum()):,}, E->C {int(agg.o_ec.sum()):,}; share of C<->E transitions in 2-segment chunks "
              f"(direction = which state comes first): {(two.o_ce.sum() + two.o_ec.sum()) / (agg.o_ce.sum() + agg.o_ec.sum()):.2f}")
        zm, zs, zn = literal_shuffle_check(segs, np.random.default_rng(a.seed + 7))
        lo, hi = WINDOWS[w]; Lw = lab[:, (tm >= lo) & (tm <= hi)][per.subject_id.isin(subj_index).to_numpy()]; tt_ = tm[(tm >= lo) & (tm <= hi)]
        pc, pe = (Lw == C).mean(0), (Lw == E).mean(0); both = (Lw == C).any(1) & (Lw == E).any(1)
        first_c, first_e = np.argmax(Lw == C, 1)[both], np.argmax(Lw == E, 1)[both]
        print(f"[{w}] stimulus-locked time course: P(C) {pc[0]:.3f}->{pc[-1]:.3f} (r with time {np.corrcoef(tt_, pc)[0, 1]:+.2f}), P(E) {pe[0]:.3f}->{pe[-1]:.3f} (r {np.corrcoef(tt_, pe)[0, 1]:+.2f}); "
              f"in trials containing both, C appears before E in {np.mean(first_c < first_e):.2f}")
        print(f"[{w}] literal constrained shuffle vs exact null, z of mean C->E over {zn} trials with variable outcome: mean {zm:+.3f}, SD {zs:.3f} (expected ~0 and ~1)")
        S_ce, S_ec, E_ce, E_ec, V_ce, V_ec = surrogate_totals(t, n_subj, a.n_surr, rng)
        assert np.allclose(E_ce, E_ec), "null expectation of C->E and E->C should be equal (reversal symmetry)"
        assert np.isfinite(S_ce).all() and np.isfinite(S_ec).all()
        nulls[w] = (S_ce, S_ec, E_ce, E_ec)
        for s in range(n_subj):
            for c in range(2):
                N, O_ce, O_ec = (agg.loc[(s, c)] if (s, c) in agg.index else (0, 0, 0))
                rec = {"level": "subject", "analysis": "subject_surrogate", "window": w, "condition": CONDS[c], "subject_id": fixed.subject_id.iat[s], "group": fixed.group.iat[s],
                       "n_transitions": int(N), "n_trials": int(((tr.subject_id == fixed.subject_id.iat[s]) & (tr.condition == CONDS[c])).sum()),
                       "obs_CE": int(O_ce), "obs_EC": int(O_ec), "exp_CE": E_ce[s, c], "exp_EC": E_ec[s, c], "null_sd_CE": np.sqrt(V_ce[s, c]), "null_sd_EC": np.sqrt(V_ec[s, c]),
                       "excess_CE": O_ce - E_ce[s, c], "excess_EC": O_ec - E_ec[s, c], "asymmetry": O_ce - O_ec}
                for k, src in (("CE", "CE"), ("EC", "EC")): rec[f"observed_share_{k}"], rec[f"expected_share_{k}"] = (rec[f"obs_{src}"] / N, rec[f"exp_{src}"] / N) if N else (np.nan, np.nan)
                rec["excess_share_CE"], rec["excess_share_EC"] = rec["observed_share_CE"] - rec["expected_share_CE"], rec["observed_share_EC"] - rec["expected_share_EC"]
                rec["asymmetry_share"] = rec["asymmetry"] / N if N else np.nan
                rec["p_surr_CE"] = plus_one(np.abs(S_ce[s, c] - E_ce[s, c]), abs(O_ce - E_ce[s, c]))
                rec["p_surr_EC"] = plus_one(np.abs(S_ec[s, c] - E_ec[s, c]), abs(O_ec - E_ec[s, c]))
                rec["p_surr_asym"] = plus_one(np.abs(S_ce[s, c] - S_ec[s, c]), abs(O_ce - O_ec))
                subj_rows.append(rec)
    sub = pd.DataFrame(subj_rows)
    verify_p23(sub, a.p23_dir or P23_DIR)
    nz = sub[sub.n_transitions == 0]
    if len(nz): print(f"[sample] subject-conditions with no transitions (excluded from share statistics): {nz[['window', 'condition', 'subject_id']].values.tolist()}")

    # ---------------- population-level inference (unit = subject)
    pop_rows = []; sid = fixed.subject_id.to_numpy(); grp = fixed.group.to_numpy()
    for w in WINDOWS:
        S_ce, S_ec, E_ce, E_ec = nulls[w]
        for ci, c in enumerate(CONDS):
            sw = sub[(sub.window == w) & (sub.condition == c)].set_index("subject_id").loc[sid]
            N = sw.n_transitions.to_numpy(float); ok_n = N > 0
            obs = {"C->E": (sw.obs_CE - sw.exp_CE).to_numpy(), "E->C": (sw.obs_EC - sw.exp_EC).to_numpy(), "asymmetry": (sw.obs_CE - sw.obs_EC).to_numpy()}
            nul = {"C->E": S_ce[:, ci] - E_ce[:, ci, None], "E->C": S_ec[:, ci] - E_ec[:, ci, None], "asymmetry": S_ce[:, ci] - S_ec[:, ci]}
            for pop in POPS:
                m = ok_n & (np.ones_like(ok_n) if pop == "All" else (grp == pop))
                for meas in MEASURES:
                    x = obs[meas][m] / N[m]; T_obs = x.mean(); T_null = (nul[meas][m] / N[m, None]).mean(axis=0)
                    tt = stats.ttest_1samp(x, 0)
                    pop_rows.append({"level": "population", "analysis": "surrogate_population", "window": w, "condition": c, "measure": meas, "group": pop, "n_subjects": int(m.sum()),
                                     "estimate": T_obs, "estimate_type": "mean subject excess_share" if meas != "asymmetry" else "mean subject asymmetry_share (null mean 0)",
                                     "mean_observed_share": (sw.obs_CE if meas != "E->C" else sw.obs_EC).to_numpy()[m].__truediv__(N[m]).mean() if meas != "asymmetry" else np.nan,
                                     "mean_expected_share": ((sw.exp_CE if meas == "C->E" else sw.exp_EC).to_numpy()[m] / N[m]).mean() if meas != "asymmetry" else 0.0,
                                     "null_sd": T_null.std(ddof=1), "z_vs_null": T_obs / T_null.std(ddof=1), "p_surrogate": plus_one(np.abs(T_null), abs(T_obs)),
                                     "n_subjects_p05": int((sw[{"C->E": "p_surr_CE", "E->C": "p_surr_EC", "asymmetry": "p_surr_asym"}[meas]].to_numpy()[m] < ALPHA).sum()),
                                     "t_subjects": tt.statistic, "p_t_subjects": tt.pvalue, "n_surr": a.n_surr, "seed": a.seed,
                                     "family": f"surrogate_{'All' if pop == 'All' else 'PD_Control'}"})
        # group difference (OLS HC3, age + male); Inc - Con contrasts are P2.3's primary tests and are not repeated
        wide = sub[sub.window == w].pivot(index="subject_id", columns="condition", values=["excess_share_CE", "excess_share_EC", "asymmetry_share"]).loc[sid]
        X = sm.add_constant(np.column_stack([(grp == "PD").astype(float), fixed.age.to_numpy(float), (fixed.gender == "M").to_numpy(float)]))
        for meas, col in zip(MEASURES, ["excess_share_CE", "excess_share_EC", "asymmetry_share"]):
            for c in CONDS:
                y = wide[(col, c)].to_numpy(); ok = np.isfinite(y); f = sm.OLS(y[ok], X[ok]).fit(cov_type="HC3"); ci = f.conf_int()[1]
                pop_rows.append({"level": "population", "analysis": "group_difference", "window": w, "condition": c, "measure": meas, "group": "PD-Control", "n_subjects": int(ok.sum()),
                                 "estimate": f.params[1], "estimate_type": f"age/sex-adjusted PD - Control in {col} (OLS HC3)", "ci_low": ci[0], "ci_high": ci[1],
                                 "t_subjects": f.tvalues[1], "p_t_subjects": f.pvalues[1], "family": "group_difference"})
    pop = pd.DataFrame(pop_rows)
    for fam, g in pop.groupby("family"):
        pcol = "p_surrogate" if fam.startswith("surrogate") else "p_t_subjects"
        pop.loc[g.index, "p_fdr"] = multipletests(g[pcol], method="fdr_bh")[1]; pop.loc[g.index, "fdr_on"] = pcol; pop.loc[g.index, "n_tests_family"] = len(g)
        if fam.startswith("surrogate"): pop.loc[g.index, "p_t_subjects_fdr"] = multipletests(g.p_t_subjects, method="fdr_bh")[1]
    pop["sig_fdr"] = pop.p_fdr < ALPHA

    # ---------------- reproducibility
    t_chk, *_ = window_tables(lab, tm, per, subj_index, "n2")
    r1 = surrogate_totals(t_chk, n_subj, 200, np.random.default_rng(a.seed))[0]; r2 = surrogate_totals(t_chk, n_subj, 200, np.random.default_rng(a.seed))[0]
    print(f"\n[verify] same seed -> identical surrogate realizations: {np.array_equal(r1, r2)}")
    print(f"[verify] null expectation C->E == E->C for every subject-condition-window (reversal symmetry): True; all surrogate statistics finite: True")
    out = pd.concat([pop, sub], ignore_index=True)
    out.to_csv(OUT_CSV, index=False)

    # ---------------- figure: All subjects, null of the population mean vs observed
    fig, axes = plt.subplots(3, 4, figsize=(15, 9.5))
    for j, (w, c) in enumerate([(w, c) for w in WINDOWS for c in CONDS]):
        S_ce, S_ec, E_ce, E_ec = nulls[w]; ci = CONDS.index(c)
        sw = sub[(sub.window == w) & (sub.condition == c)].set_index("subject_id").loc[sid]; N = sw.n_transitions.to_numpy(float); m = N > 0
        nul = {"C->E": S_ce[:, ci] - E_ce[:, ci, None], "E->C": S_ec[:, ci] - E_ec[:, ci, None], "asymmetry": S_ce[:, ci] - S_ec[:, ci]}
        for i, meas in enumerate(MEASURES):
            ax = axes[i, j]; T_null = (nul[meas][m] / N[m, None]).mean(axis=0) * 100
            r = pop[(pop.analysis == "surrogate_population") & (pop.window == w) & (pop.condition == c) & (pop.measure == meas) & (pop.group == "All")].iloc[0]
            ax.hist(T_null, bins=50, color="0.78", edgecolor="white", lw=0.3, density=True); ax.axvline(0, color="0.5", lw=0.6, ls=":")
            ax.axvline(r.estimate * 100, color="#C44E52" if meas != "E->C" else "#4C72B0", lw=2)
            for g, col, mk in (("PD", "#C44E52", "v"), ("Control", "#4C72B0", "^")):
                rg = pop[(pop.analysis == "surrogate_population") & (pop.window == w) & (pop.condition == c) & (pop.measure == meas) & (pop.group == g)].iloc[0]
                ax.plot(rg.estimate * 100, 0, mk, color=col, ms=8, clip_on=False, zorder=5, label=g if (i == 0 and j == 0) else None)
            sig = r.p_fdr < ALPHA
            ax.text(0.03, 0.96, f"obs = {r.estimate * 100:+.2f} %p\nz = {r.z_vs_null:+.1f}\np = {r.p_surrogate:.4f}, q = {r.p_fdr:.4f}{' *' if sig else ''}\np(t, subjects) = {r.p_t_subjects:.3g}",
                    transform=ax.transAxes, va="top", fontsize=7.8, fontweight="bold" if sig else "normal", bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="0.8", alpha=0.92))
            ax.spines[["top", "right"]].set_visible(False); ax.set_yticks([])
            if i == 0: ax.set_title(f"{WIN_LABEL[w]} — {c.capitalize()}", fontsize=10.5, fontweight="bold")
            if j == 0: ax.set_ylabel({"C->E": "Excess C→E share\n(obs − null, %p)", "E->C": "Excess E→C share\n(obs − null, %p)", "asymmetry": "Asymmetry share\n(C→E − E→C, %p)"}[meas], fontsize=9.5)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.5, 0.955), ncol=2, frameon=False, fontsize=9, title="Observed group means (markers on x-axis)", title_fontsize=8.5)
    fig.suptitle(f"Constrained segment-shuffle null: mean subject statistic, all subjects (N = {n_subj}, {a.n_surr:,} realizations, seed {a.seed})", fontsize=12, fontweight="bold")
    fig.text(0.5, 0.022, "Grey: surrogate null of the subject-mean statistic (segment order shuffled within trial chunks; labels, durations and transition counts preserved). Line: observed mean, all subjects.", ha="center", fontsize=7.6, color="0.35")
    fig.text(0.5, 0.006, "p: plus-one surrogate p (two-sided, sharp null); q: BH-FDR over the 12 all-subject surrogate tests; p(t, subjects): random-effects one-sample t across subjects.", ha="center", fontsize=7.6, color="0.35")
    fig.tight_layout(rect=(0, 0.035, 1, 0.9)); fig.savefig(OUT_FIG, dpi=300); plt.close(fig)

    with pd.option_context("display.width", 240, "display.float_format", "{:.4g}".format, "display.max_rows", 100):
        cols = ["analysis", "window", "condition", "measure", "group", "n_subjects", "estimate", "z_vs_null", "p_surrogate", "n_subjects_p05", "p_t_subjects", "p_fdr", "sig_fdr"]
        print("\n[results]\n" + pop[cols].to_string(index=False))
    print(f"\nSaved: {OUT_CSV}\n       {OUT_FIG}")


if __name__ == "__main__":
    main()