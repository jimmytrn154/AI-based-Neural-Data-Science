"""Ablation "without E" (professor's request, Dec 6): the official K5 templates with E removed.

Pre-specified before any result (request of Dec 6): report whatever comes out; existing
pipeline and settings only; no existing result is changed (every output goes to
results/ablation_noE/ or to *_noE label files).

Templates: results/templates/templates_K5.fif with E dropped (A, B, C, D; maps unchanged).
Back-fit exactly as the K5 analyses (ms.backfit with config microstates.backfit: smoothing
factor 10, half window 10, min segment 5 samples, reject edges; 2-20 Hz, 250 Hz), so a sample
that K5 called E goes to its best A-D template (up to smoothing / short-segment merging).

Stage ``task`` (Finding 1)
  Continuous Rest, Simon, Oddball, IntervalTiming; subjects as in the K5 analyses
  (pp.select_subjects). Recording QC recomputed for the A-D set: template GEV on all GFP peaks
  after the 3-SD cut, robust z per task, exclude z < -3 (microstates.recording_qc; no refit,
  as phase 4a). Stats as scripts/p4a_stats.py, states A-D: Task - Rest (sign-flip of the mean,
  10000 flips; bootstrap CI 2000) and PD - control (OLS ~ group + age + sex, HC3), BH over the
  8 tests per task; Simon, Oddball, IntervalTiming each its own family.
  E reassignment: for every recording in both the K5 and the A-D sample, the share of K5-E
  samples labelled A / B / C / D (or unlabelled) without E; Simon - Rest mean with bootstrap CI
  (descriptive, no test).
Stage ``conflict`` (Finding 2)
  Simon cue-locked epochs, trials as simon_conditions.keep_trials (correct, not badEpoch,
  RT 150-1500 ms), >= 40 per condition; each trial filtered 2-20 Hz over the full epoch,
  resampled to 250 Hz, back-fitted, then cropped to -200..800 ms (as seonwoo S4); P(state) over
  labelled trials per time point; conflict effect = window mean of P(X|incongruent) -
  P(X|congruent), N2 200-350 ms and late 400-750 ms (inclusive). The K5 templates are
  back-fitted in the same loop to check that this code reproduces conflict.csv and to locate
  the former E samples in the epochs.
  PD - control on Delta C (N2, late): the P2.4 Freedman-Lane function itself
  (P2_4_bohyeon/src/P2_4_permutation_tests.py), Y ~ PD + age + male, HC3 t, 10000 permutations,
  seed = config random_seed, max-statistic over the tests in the family; P2.4 sample (136).
  Family without E = the 2 C tests (Delta E and Delta E - Delta C do not exist). For a like-for-like
  comparison the K5 Delta C values are run through the same 2-test family (reference rows);
  the official K5 result (6-test family) is unchanged and read from P2.4's file.

Outputs (results/ablation_noE/)
  generalization_noE.csv, conflict_noE.csv, e_reassignment_noE.csv,
  microstates_<task>_noE.csv (per subject, no demographics), recording_qc_noE.csv,
  conflict_values_noE.csv (per subject Delta X, A-D and the K5 recomputation; no demographics)
Labels: results/labels/<sid>_task-<Task>_labels_noE.npy (git-ignored)

Run from the repo root:  python scripts/ablation_noE.py [task|stats|conflict|all]
"""
import argparse
import logging
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import mne
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from joblib import Parallel, delayed
from statsmodels.stats.multitest import multipletests

from src import features
from src import io as pio
from src import microstates as ms
from src import preprocess as pp

logging.getLogger("mne").setLevel(logging.ERROR)
cfg = pio.load_config()
SEED = cfg["random_seed"]
SFREQ = cfg["preprocessing"]["resample_hz"]
OUT = REPO / "results" / "ablation_noE"
STATES = list("ABCD")
TASKS = {"Rest": "rest", "Simon": "simon", "Oddball": "oddball", "IntervalTiming": "timing"}
FEAT = REPO / "results" / "features"
N_FLIPS, N_BOOT = 10000, 2000


def templates_noE():
    """templates_K5.fif with E dropped: A-D maps, names and order unchanged."""
    k5 = ms.load_templates(5, cfg)
    assert list(k5.cluster_names) == ["A", "B", "C", "D", "E"]
    t = k5.copy()
    t._n_clusters = 4
    t._cluster_centers_ = k5.cluster_centers_[:4].copy()
    t._cluster_names = list(k5.cluster_names[:4])
    labels = t._labels_.copy()
    labels[labels == 4] = -1              # fitted labels are not used by predict
    t._labels_ = labels
    assert np.array_equal(t.cluster_centers_, k5.cluster_centers_[:4])
    return t


def labels_path_noE(sid, task):
    p = ms.labels_path(sid, task, cfg)
    return p.with_name(p.stem + "_noE" + p.suffix)


# ------------------------------------------------------------------ stage task
def recording(sid, task, templates):
    start = time.perf_counter()
    raw = pp.preprocess_raw(pio.load_continuous(sid, task, cfg), cfg)
    seg = ms.backfit(raw, templates, cfg, smoothing=True)
    np.save(labels_path_noE(sid, task), seg.labels)
    row = {"subject_id": sid, **ms.segmentation_metrics(seg, TASKS[task])}
    peaks = ms.extract_peaks(raw, cfg)
    qc = {"subject_id": sid, "task": task, "gev_template": ms.template_gev(templates, peaks),
          "n_peaks": peaks.get_data().shape[1],
          "median_segment_ms": float(np.median(ms.segment_durations_ms(seg.labels, SFREQ))),
          "seconds": time.perf_counter() - start}
    return row, qc


def stage_task():
    t = templates_noE()
    print("Back-fit options:", ms.backfit_options(cfg), "| states:", t.cluster_names)
    jobs = []
    for task in TASKS:
        table, _ = pp.select_subjects(task, cfg)
        jobs += [(sid, task) for sid in sorted(table.subject_id)]
        print(f"{task}: {len(table)} subjects pass the subject rules")
    t0 = time.perf_counter()
    res = Parallel(n_jobs=12, verbose=2)(delayed(recording)(sid, task, t) for sid, task in jobs)
    print(f"Wall-clock {(time.perf_counter() - t0) / 60:.1f} min for {len(jobs)} recordings")
    qc = ms.flag_recordings(pd.DataFrame([r[1] for r in res]), cfg)
    qc.to_csv(OUT / "recording_qc_noE.csv", index=False)
    for task, prefix in TASKS.items():
        rows = pd.DataFrame([r[0] for r, (_, tk) in zip(res, jobs) if tk == task]).set_index("subject_id")
        q = qc[qc.task == task].set_index("subject_id")
        flagged = sorted(q.index[q.excluded])
        cov = rows[[f"{prefix}_cov_{s}" for s in STATES]]
        print(f"{task}: {len(rows)} recordings, QC excluded {flagged}; coverage sums to 100: "
              f"{np.allclose(cov.sum(axis=1), 100, atol=0.01)}; median segment ms "
              f"{q.median_segment_ms.median():.0f} (range {q.median_segment_ms.min():.0f}-"
              f"{q.median_segment_ms.max():.0f}); median coverage {cov.median().round(1).to_dict()}")
        rows.loc[flagged, :] = np.nan
        rows.sort_index().to_csv(OUT / f"microstates_{prefix}_noE.csv")
    e_reassignment()


def k5_samples():
    """K5 per-task samples (recordings included after K5 QC), as used by p4a_stats."""
    micro = pd.read_csv(FEAT / "microstates_task.csv").set_index("subject_id")
    out = {"Rest": micro.rest_cov_E.dropna().index, "Simon": micro.simon_cov_E.dropna().index,
           "Oddball": pd.read_csv(FEAT / "microstates_oddball.csv").set_index("subject_id").oddball_cov_E.dropna().index,
           "IntervalTiming": pd.read_csv(FEAT / "microstates_timing.csv").set_index("subject_id").timing_cov_E.dropna().index}
    return {k: set(v) for k, v in out.items()}


def e_reassignment():
    """Where K5-E samples go without E, per recording (continuous data)."""
    k5 = k5_samples()
    rows = []
    for task, prefix in TASKS.items():
        noE = pd.read_csv(OUT / f"microstates_{prefix}_noE.csv").set_index("subject_id")
        ids = sorted(k5[task] & set(noE[f"{prefix}_cov_A"].dropna().index))
        for sid in ids:
            a, b = np.load(ms.labels_path(sid, task, cfg)), np.load(labels_path_noE(sid, task))
            assert a.shape == b.shape
            r = {"subject_id": sid, "task": task}
            for i, name in enumerate("ABCDE"):
                m = a == i
                r[f"k5_n_{name}"] = int(m.sum())
                if name == "E":
                    for j, dst in enumerate(STATES):
                        r[f"E_to_{dst}"] = float(np.mean(b[m] == j))
                    r["E_to_unlabelled"] = float(np.mean(b[m] == -1))
                else:   # how stable the other states are (descriptive)
                    r[f"{name}_kept"] = float(np.mean(b[m] == i))
            r["changed_share_all"] = float(np.mean(a[a >= 0] != b[a >= 0]))
            rows.append(r)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "e_reassignment_per_recording_noE.csv", index=False)
    return df


# ------------------------------------------------------------------ stage stats
def sign_flip_mean(d, signs):       # verbatim from scripts/p4a_stats.py
    obs = abs(d.mean())
    null = np.abs((signs * d[None, :]).sum(axis=1)) / len(d)
    return (np.sum(null >= obs - 1e-12) + 1) / (len(null) + 1)


def boot_ci_mean(d, rng):           # verbatim from scripts/p4a_stats.py
    idx = rng.integers(0, len(d), (N_BOOT, len(d)))
    return np.percentile(d[idx].mean(axis=1), [2.5, 97.5])


def demographics():
    subj = pio.load_subjects(cfg).set_index("subject_id")
    return pd.DataFrame({"group": subj["group"].map({"PD": 1, "Control": 0}),
                         "age": subj["age"].astype(float),
                         "sex": subj["gender"].map({"M": 1, "F": 0})})


def stage_stats():
    """Same code as scripts/p4a_stats.py with STATES = A-D and Simon as its own family."""
    cov = {task: pd.read_csv(OUT / f"microstates_{p}_noE.csv").set_index("subject_id")[
        [f"{p}_cov_{s}" for s in STATES]].set_axis(STATES, axis=1) for task, p in TASKS.items()}
    rest = cov.pop("Rest").dropna()
    demo = demographics()
    rows = []
    for task, tcov in cov.items():
        tcov = tcov.dropna()
        ids = sorted(set(tcov.index) & set(rest.index))
        diff = tcov.loc[ids] - rest.loc[ids]
        rng = np.random.default_rng(SEED)
        signs = rng.choice([-1.0, 1.0], size=(N_FLIPS, len(ids)))
        for s in STATES:
            d = diff[s].to_numpy()
            lo, hi = boot_ci_mean(d, np.random.default_rng(SEED))
            rows.append({"task": task, "family": task, "test": "task_minus_rest", "state": s,
                         "n": len(d), "n_pd": int(demo.loc[ids, "group"].sum()),
                         "n_control": int((demo.loc[ids, "group"] == 0).sum()),
                         "estimate": d.mean(), "ci_low": lo, "ci_high": hi,
                         "estimate_type": "mean change (points)", "median": float(np.median(d)),
                         "p": sign_flip_mean(d, signs), "p_method": f"sign-flip, {N_FLIPS} flips"})
        g = tcov.join(demo, how="inner").dropna(subset=["group", "age", "sex"])
        for s in STATES:
            fit = smf.ols(f"{s} ~ group + age + sex", data=g).fit(cov_type="HC3")
            lo, hi = fit.conf_int().loc["group"]
            rows.append({"task": task, "family": task, "test": "pd_minus_control", "state": s,
                         "n": int(fit.nobs), "n_pd": int(g.group.sum()), "n_control": int((g.group == 0).sum()),
                         "estimate": fit.params["group"], "ci_low": lo, "ci_high": hi,
                         "estimate_type": "OLS coefficient, PD - control (points), age + sex",
                         "median": np.nan, "p": fit.pvalues["group"], "p_method": "OLS HC3"})
    out = pd.DataFrame(rows)
    out["q"] = np.nan
    for task in cov:
        m = out.task == task
        out.loc[m, "q"] = multipletests(out.loc[m, "p"], method="fdr_bh")[1]
    out["templates"] = "K5 without E (A-D)"
    out.to_csv(OUT / "generalization_noE.csv", index=False)
    pd.set_option("display.width", 200)
    print(out[["task", "test", "state", "n", "estimate", "ci_low", "ci_high", "p", "q"]].round(4).to_string(index=False))


# ------------------------------------------------------------------ stage conflict
MONTAGE = "colin27_1005" if "colin27_1005" in mne.channels.get_builtin_montages() else "standard_1005"
WINDOWS = {"n2": cfg["simon_conditions"]["windows_ms"]["n2"],
           "late": cfg["simon_conditions"]["windows_ms"]["theta"]}   # config name 'theta' = late window


def epoch_labels(sid, template_sets, batch_size=32):
    """Back-fit every kept Simon cue epoch (seonwoo S4 code path) with each template set."""
    ep = pio.load_epochs(sid, "Simon", "cue", cfg)
    trials = pio.match_trials(ep, pio.load_trials(sid, "Simon", cfg), "cue")
    keep = (trials["beh_accuracy"].eq(1) & ~trials["bad_epoch"]
            & trials["beh_rt"].between(150, 1500)).to_numpy()
    rows = np.flatnonzero(keep)
    condition = trials.loc[keep, "beh_congruentcondition"].to_numpy()
    assert np.isin(condition, [1, 2]).all()
    names = list(template_sets["noE"].info["ch_names"])
    out = {k: [] for k in template_sets}
    times = None
    for start in range(0, len(rows), batch_size):
        take = rows[start:start + batch_size]
        chunk = ep.copy()
        chunk["data"], chunk["bad_epoch"] = ep["data"][take], ep["bad_epoch"][take]
        inst = pio.epochs_to_mne(chunk, montage=MONTAGE)
        inst.reorder_channels(names)
        inst.filter(*cfg["preprocessing"]["bandpass_hz"], verbose="error")
        inst.resample(SFREQ, verbose="error")
        times = np.round(inst.times * 1000, 6)
        for key, t in template_sets.items():
            out[key].append(ms.backfit(inst, t, cfg).labels.astype(np.int16))
    lo, hi = cfg["simon_conditions"]["analysis_window_ms"]
    w = (times >= lo) & (times <= hi)
    return {k: np.concatenate(v)[:, w] for k, v in out.items()}, times[w], condition


def conflict_subject(sid, template_sets):
    labels, times, condition = epoch_labels(sid, template_sets)
    counts = [int((condition == c).sum()) for c in (1, 2)]
    row = {"subject_id": sid, "n_congruent": counts[0], "n_incongruent": counts[1]}
    for key, lab in labels.items():
        names = list(template_sets[key].cluster_names)
        p = [features.state_probabilities(lab[condition == c], len(names)) for c in (1, 2)]
        diff = p[1] - p[0]
        for wname, win in WINDOWS.items():
            mask = (times >= win[0]) & (times <= win[1])
            complete = np.isfinite(p[0][:, mask]).all() and np.isfinite(p[1][:, mask]).all()
            for s, name in enumerate(names):
                row[f"{key}_{wname}_{name}"] = (features.window_mean(diff[s], times, win)
                                                if complete else np.nan)
    # where K5-E samples go in the epochs (all kept trials, -200..800 ms), by window
    a, b = labels["K5"], labels["noE"]
    for wname, win in {"all": (times[0], times[-1]), **WINDOWS}.items():
        mask = (times >= win[0]) & (times <= win[1])
        e = a[:, mask] == 4
        row[f"epochE_{wname}_n"] = int(e.sum())
        for j, dst in enumerate(STATES):
            row[f"epochE_{wname}_to_{dst}"] = float(np.mean(b[:, mask][e] == j))
    return row


def stage_conflict():
    sets = {"noE": templates_noE(), "K5": ms.load_templates(5, cfg)}
    audit = pd.read_csv(REPO / "seonwoo_S1-S6_review" / "results" / "features" / "seonwoo_erp_qc.csv")
    s2 = sorted(audit.loc[audit.status.eq("included"), "subject_id"])
    fixed = pd.read_csv(REPO / "P2_4_bohyeon" / "results" / "p2_4_fixed_subjects.csv")
    ids = sorted(fixed.subject_id)
    assert set(ids) <= set(s2)
    qc = pd.read_csv(OUT / "recording_qc_noE.csv")
    simon_flag = set(qc.loc[(qc.task == "Simon") & qc.excluded, "subject_id"])
    print(f"P2.4 sample {len(ids)}; A-D Simon QC flags {sorted(simon_flag)}; "
          f"flagged inside the P2.4 sample: {sorted(simon_flag & set(ids))}")
    t0 = time.perf_counter()
    res = Parallel(n_jobs=10, verbose=2)(delayed(conflict_subject)(sid, sets) for sid in ids)
    minutes = (time.perf_counter() - t0) / 60
    print(f"Epoch back-fit wall-clock {minutes:.1f} min for {len(ids)} subjects")
    vals = pd.DataFrame(res).set_index("subject_id").sort_index()
    assert (vals[["n_congruent", "n_incongruent"]] >= cfg["subjects"]["simon"]["min_trials_per_condition"]).all().all()
    audit_counts = audit.set_index("subject_id").loc[vals.index, ["n_congruent", "n_incongruent"]].astype(int)
    print("Trial counts equal the S2 audit:", (audit_counts.values == vals[["n_congruent", "n_incongruent"]].values).all())
    vals.to_csv(OUT / "conflict_values_noE.csv")

    # reproduction check: K5 recomputed here vs conflict.csv
    orig = pd.read_csv(REPO / "seonwoo_S1-S6_review" / "results" / "features" / "conflict.csv").set_index("subject_id")
    worst = max(np.nanmax(np.abs(vals[f"K5_{w}_{s}"] - orig.loc[vals.index, f"simon_conflict_{'n2' if w == 'n2' else 'theta'}_{s}"]))
                for w in WINDOWS for s in "ABCDE")
    print(f"K5 conflict values reproduce conflict.csv: max |diff| = {worst:.2e}")
    return vals, worst, minutes


def conflict_tests(vals, reproduce_diff):
    sys.path.insert(0, str(REPO / "P2_4_bohyeon" / "src"))
    import P2_4_permutation_tests as p24   # P2.4 code itself: design, hc3_t, freedman_lane, plus_one_p
    fixed = pd.read_csv(REPO / "P2_4_bohyeon" / "results" / "p2_4_fixed_subjects.csv")
    d = fixed[["subject_id", "group", "age", "gender"]].sort_values("subject_id").reset_index(drop=True)
    assert list(d.subject_id) == list(vals.index)
    rows = []
    # check: P2.4's own K5 values == conflict.csv values used here
    for key, label in (("noE", "K5 without E (A-D)"), ("K5", "K5 (official templates), same 2-test family")):
        Y = np.column_stack([vals[f"{key}_{w}_C"].to_numpy(float) for w in WINDOWS])
        assert np.isfinite(Y).all()
        perms, null, beta, se, t_obs = p24.freedman_lane(d, Y, 10000, SEED)
        p_perm = p24.plus_one_p(np.abs(null), np.abs(t_obs))
        tmax = np.abs(null).max(axis=1)
        p_fwer = p24.plus_one_p(tmax[:, None], np.abs(t_obs))
        for j, w in enumerate(WINDOWS):
            fit = smf.ols("y ~ pd_ + age + male", data=pd.DataFrame(
                {"y": Y[:, j], "pd_": (d.group == "PD").astype(float), "age": d.age.astype(float),
                 "male": (d.gender == "M").astype(float)})).fit(cov_type="HC3")
            lo, hi = fit.conf_int().loc["pd_"]
            pdm = (d.group == "PD").to_numpy()
            rows.append({"analysis": "pd_minus_control_freedman_lane", "templates": label, "window": w,
                         "window_ms": f"{WINDOWS[w][0]}-{WINDOWS[w][1]}", "state": "C",
                         "n": len(d), "n_pd": int(pdm.sum()), "n_control": int((~pdm).sum()),
                         "estimate_pp": 100 * beta[j], "ci_low_pp": 100 * lo, "ci_high_pp": 100 * hi,
                         "ci_method": "HC3 Wald 95% (descriptive)", "se_pp": 100 * se[j], "t_hc3": t_obs[j],
                         "p_parametric": fit.pvalues["pd_"], "p_perm": p_perm[j], "p_fwer_maxstat": p_fwer[j],
                         "fwer_family": "max-|t| over N2 and late Delta C (2 tests)",
                         "mean_pd_pp": 100 * Y[pdm, j].mean(), "mean_control_pp": 100 * Y[~pdm, j].mean(),
                         "n_perm": 10000, "seed": SEED})
    # official K5 result, unchanged (6-test family), for the side-by-side table
    off = pd.read_csv(REPO / "P2_4_bohyeon" / "results" / "p2_4_permutation_tests.csv")
    off = off[(off.analysis == "freedman_lane") & (off.feature == "delta_C")]
    for r in off.itertuples():
        w = "n2" if r.window == "n2" else "late"
        rows.append({"analysis": "pd_minus_control_freedman_lane", "templates": "K5 official (P2.4 file, 6-test family)",
                     "window": w, "window_ms": f"{WINDOWS[w][0]}-{WINDOWS[w][1]}", "state": "C", "n": r.n,
                     "n_pd": r.n_pd, "n_control": r.n_control, "estimate_pp": 100 * r.estimate,
                     "ci_low_pp": 100 * (r.estimate - 1.959963984540054 * r.se), "ci_high_pp": 100 * (r.estimate + 1.959963984540054 * r.se),
                     "ci_method": "HC3 Wald 95% (from P2.4 estimate and SE)", "se_pp": 100 * r.se, "t_hc3": r.statistic_obs,
                     "p_parametric": r.p_parametric, "p_perm": r.p_perm, "p_fwer_maxstat": r.p_fwer_maxstat,
                     "fwer_family": "max-|t| over Delta C, Delta E, Delta E - Delta C x N2, theta (6 tests)",
                     "n_perm": r.n_perm, "seed": r.seed})
    # where the former E samples went, Simon epochs (descriptive)
    for wname in ("all", *WINDOWS):
        for dst in STATES:
            x = vals[f"epochE_{wname}_to_{dst}"].to_numpy()
            lo, hi = boot_ci_mean(x, np.random.default_rng(SEED))
            rows.append({"analysis": "E_reassignment_simon_epochs", "templates": "K5 E -> A-D",
                         "window": wname, "state": dst, "n": len(x),
                         "estimate_pp": 100 * x.mean(), "ci_low_pp": 100 * lo, "ci_high_pp": 100 * hi,
                         "ci_method": "bootstrap 2000 over subjects (descriptive, no test)",
                         "note": "mean over subjects of the share of K5-E samples labelled X without E (kept trials)"})
    # where the former E samples went, continuous Rest vs Simon (and Oddball / Timing)
    er = pd.read_csv(OUT / "e_reassignment_per_recording_noE.csv")
    for task in TASKS:
        sub = er[er.task == task]
        for dst in STATES + ["unlabelled"]:
            x = sub[f"E_to_{dst}"].to_numpy()
            lo, hi = boot_ci_mean(x, np.random.default_rng(SEED))
            rows.append({"analysis": "E_reassignment_continuous", "templates": "K5 E -> A-D", "window": task,
                         "state": dst, "n": len(x), "estimate_pp": 100 * x.mean(), "ci_low_pp": 100 * lo,
                         "ci_high_pp": 100 * hi, "ci_method": "bootstrap 2000 over recordings (descriptive, no test)",
                         "note": "mean over recordings of the share of K5-E samples labelled X without E"})
    rs = er.pivot(index="subject_id", columns="task")
    both = rs.dropna(subset=[("E_to_A", "Rest"), ("E_to_A", "Simon")]).index
    for dst in STATES:
        x = (rs.loc[both, (f"E_to_{dst}", "Simon")] - rs.loc[both, (f"E_to_{dst}", "Rest")]).to_numpy()
        lo, hi = boot_ci_mean(x, np.random.default_rng(SEED))
        rows.append({"analysis": "E_reassignment_continuous", "templates": "K5 E -> A-D", "window": "Simon - Rest",
                     "state": dst, "n": len(x), "estimate_pp": 100 * x.mean(), "ci_low_pp": 100 * lo,
                     "ci_high_pp": 100 * hi, "ci_method": "bootstrap 2000 over subjects (descriptive, no test)",
                     "note": "paired difference in the share of K5-E samples going to X"})
    out = pd.DataFrame(rows)
    out["k5_reproduction_max_abs_diff"] = reproduce_diff
    out.to_csv(OUT / "conflict_noE.csv", index=False)
    pd.set_option("display.width", 250)
    print(out.round(4).to_string(index=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", nargs="?", default="all", choices=["task", "stats", "conflict", "all"])
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    T0 = time.perf_counter()
    if a.stage in ("task", "all"):
        stage_task()
    if a.stage in ("stats", "all"):
        stage_stats()
    if a.stage in ("conflict", "all"):
        vals, diff, _ = stage_conflict()
        conflict_tests(vals, diff)
    print(f"Total runtime {(time.perf_counter() - T0) / 60:.1f} min")
