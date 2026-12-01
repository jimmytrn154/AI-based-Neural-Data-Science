"""Subject flow and named samples (no analysis is rerun).

Writes
  results/tables/subject_flow.csv  step-by-step N with the subject_ids removed
  results/tables/samples.csv       subject_id x {rest, paired, conflict, prediction} (bool)

Rules come from config.yaml through the functions in src/ (select_subjects,
select_rest_vs_simon, qc_table, match_trials); the recording QC flags and all
analysis Ns are read from existing result files, never recomputed.

Run from the repo root:  python scripts/subject_flow.py
Needs the dataset (paths.data_root) and the local, git-ignored
results/templates/recording_qc.csv (written by notebooks/chuong_final_templates.py).
"""
import inspect
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import h5py
import numpy as np
import pandas as pd

from src import io as pio
from src import microstates as ms
from src import preprocess as pp

cfg = pio.load_config()
rules = cfg["subjects"]
idc = rules["id_column"]
max_interp = rules["max_interpolated_channels"]
min_trials = rules["simon"]["min_trials_per_condition"]
allowed = rules["simon"]["allowed_trial_status"]
qc_rule = cfg["microstates"]["recording_qc"]
z_cut = qc_rule["exclude_if_z_below"]

subj = pio.load_subjects(cfg).set_index(idc)
grp = subj["group"]

rows = []


def add(section, step, ids=None, n=None, removed=None, note=""):
    """One table row. ``ids`` = sample after the step; ``removed`` = ids dropped."""
    ids = None if ids is None else sorted(ids)
    if n is None:
        n = len(ids) if ids is not None else len(removed)
    split = ""
    if ids is not None:
        vc = grp.loc[ids].value_counts()
        split = f"PD {vc.get('PD', 0)}, Control {vc.get('Control', 0)}"
    rem = sorted(removed) if removed is not None else []
    rem_split = ""
    if removed is not None and rem:
        vc = grp.loc[rem].value_counts()
        rem_split = f"PD {vc.get('PD', 0)}, Control {vc.get('Control', 0)}"
    rows.append({"section": section, "step": step, "n": n, "groups": split,
                 "removed_subject_ids": ";".join(rem), "removed_groups": rem_split,
                 "note": note})


def git_first(pattern, path):
    """Oldest commit (hash, date, subject) that added ``pattern`` to ``path``."""
    try:
        out = subprocess.run(
            ["git", "log", "--reverse", "--date=short", "--format=%h %ad %s",
             f"-S{pattern}", "--", path],
            cwd=REPO, capture_output=True, text=True, check=True).stdout.splitlines()
        return out[0] if out else "not found"
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "git unavailable"


# ----------------------------------------------------------------------
# 1. Subject rules (config subjects.*) -> Rest-Simon paired sample
# ----------------------------------------------------------------------
S = "rest_simon_paired_flow"
rest_all = set(subj.query(rules["rest"]["require"]).index)
simon_all = set(subj.query(rules["simon"]["require"]).index)
qc_rest = pp.qc_table(sorted(rest_all), "Rest", cfg)
qc_simon = pp.qc_table(sorted(simon_all), "Simon", cfg)

rest_tab, _ = pp.select_subjects("Rest", cfg)
simon_tab, _ = pp.select_subjects("Simon", cfg)
paired = set(pp.select_rest_vs_simon(rest_tab, simon_tab, cfg))

add(S, "Rest recording (has_rest == 1)", rest_all)
add(S, "Simon recording (has_simon == 1)", simon_all,
    removed=set(subj.index) - simon_all, note="removed = no Simon recording")
both0 = rest_all & simon_all
add(S, "Both Rest and Simon recordings", both0)

miss_r = set(qc_rest.index[~qc_rest["has_file"]])
miss_s = set(qc_simon.index[~qc_simon["has_file"]])
add(S, "Rest: continuous file missing", removed=miss_r)
add(S, "Simon: continuous file missing", removed=miss_s)
interp_r = set(qc_rest.index[qc_rest["nInterp"] > max_interp])
interp_s = set(qc_simon.index[qc_simon["nInterp"] > max_interp])
add(S, f"Rest: removed for nInterp > {max_interp}", removed=interp_r,
    note=f"max nInterp {qc_rest['nInterp'].max():g}")
add(S, f"Simon: removed for nInterp > {max_interp}", removed=interp_s,
    note=f"max nInterp {qc_simon['nInterp'].max():g}")
excl = {s for s in simon_all if subj.loc[s, "trials_simon"] not in allowed}
add(S, "Simon: removed for trials_simon == exclude", removed=excl,
    note=f"overlap with Simon nInterp > {max_interp}: "
         f"{';'.join(sorted(excl & interp_s)) or 'none'}")

rest_pass = rest_all - miss_r - interp_r
simon_pass = simon_all - miss_s - interp_s - excl
assert rest_pass == set(rest_tab[idc]) and simon_pass == set(simon_tab[idc])
assert rest_pass & simon_pass == paired
add(S, "Rest passing Rest rules", rest_pass)
add(S, "Simon passing Simon rules", simon_pass)
add(S, "Final paired N (Rest and Simon rules)", paired,
    removed=both0 - paired, note="select_rest_vs_simon; removed = of the 147 with both recordings")

# ----------------------------------------------------------------------
# 2. Recording QC (template GEV), K = 5 primary and K = 4 sensitivity
# ----------------------------------------------------------------------
qc_path = REPO / "results" / "templates" / "recording_qc.csv"
qc = pd.read_csv(qc_path)
fr_line = inspect.getsourcelines(ms.flag_recordings)[1]
rule_note = (
    f"rule: robust z of template GEV, (x - median) / (1.4826 * MAD) per task across recordings, "
    f"exclude recording if z < {z_cut}; procedure: {qc_rule['procedure']}; per K. "
    f"config microstates.recording_qc.exclude_if_z_below; code src/microstates.py:{fr_line} "
    f"flag_recordings, applied in notebooks/chuong_final_templates.py; flags read from "
    f"results/templates/recording_qc.csv. Rule added to config: "
    f"{git_first('exclude_if_z_below', 'config.yaml')}; implemented: "
    f"{git_first('def flag_recordings', 'src/microstates.py')}")

flagged = {}
for k in (5, 4):
    for task in ("Rest", "Simon"):
        f = qc[(qc.k == k) & (qc.task == task) & qc.excluded]
        flagged[(k, task)] = set(f.subject_id)
# cross-check against the tracked feature tables (QC-excluded recordings are NaN there)
for k, fname in ((5, "microstates_task.csv"), (4, "microstates_task_K4.csv")):
    m = pd.read_csv(REPO / "results" / "features" / fname).set_index("subject_id")
    assert set(m.index[m["rest_cov_A"].isna()]) == flagged[(k, "Rest")], (k, "Rest")
    assert set(m.index[m["simon_cov_A"].isna()]) - (set(m.index) - simon_pass) == flagged[(k, "Simon")], (k, "Simon")

add(S, "Recording QC rule (template GEV)", n=len(paired), note=rule_note)
for k in (5, 4):
    for task in ("Rest", "Simon"):
        z = qc[(qc.k == k) & (qc.task == task) & qc.excluded].set_index("subject_id")["gev_z"]
        add(S, f"K{k} recording QC: {task} recordings removed", removed=flagged[(k, task)],
            note=", ".join(f"{s} z = {v:.2f}" for s, v in z.sort_index().items())
                 + ("; K4 is sensitivity only" if k == 4 else ""))

paired_k5 = paired - flagged[(5, "Rest")] - flagged[(5, "Simon")]
paired_k4 = paired - flagged[(4, "Rest")] - flagged[(4, "Simon")]
add(S, "Paired after K5 recording QC (primary)", paired_k5, removed=paired - paired_k5)
add(S, "Paired after K4 recording QC (sensitivity)", paired_k4, removed=paired - paired_k4)

# ----------------------------------------------------------------------
# 3. >= min_trials kept trials per condition (simon_conditions.keep_trials)
# ----------------------------------------------------------------------
cond_counts = {}
for sid in sorted(simon_pass):
    with h5py.File(pio.epochs_path(sid, "Simon", "cue", cfg), "r") as fh:
        bad = np.asarray(fh["badEpoch"]).ravel().astype(bool)
    trials = pio.match_trials({"bad_epoch": bad}, pio.load_trials(sid, "Simon", cfg), "cue")
    keep = (trials["beh_accuracy"].eq(1) & ~trials["bad_epoch"]
            & trials["beh_rt"].between(150, 1500))
    c = trials.loc[keep, "beh_congruentcondition"].value_counts()
    cond_counts[sid] = (int(c.get(1, 0)), int(c.get(2, 0)))
few = {s for s, (a, b) in cond_counts.items() if min(a, b) < min_trials}
few_note = ("kept = correct, not badEpoch, 150-1500 ms RT (simon_conditions.keep_trials); "
            + ", ".join(f"{s} con {cond_counts[s][0]} / inc {cond_counts[s][1]}" for s in sorted(few)))

after40_k5 = paired_k5 - few
add(S, f"K5 paired: removed for < {min_trials} kept trials in a condition",
    removed=paired_k5 & few, note=few_note)
add(S, f"K5 paired after >= {min_trials} trials/condition", after40_k5)
nomoca = {s for s in after40_k5 if pd.isna(subj.loc[s, "moca"])}
add(S, "K5 paired: removed for missing MoCA", removed=nomoca)
add(S, "K5 paired after >= 40 trials/condition with MoCA", after40_k5 - nomoca)
after40_k4 = paired_k4 - few
add(S, f"K4 paired after >= {min_trials} trials/condition", after40_k4,
    removed=paired_k4 & few, note="sensitivity")

# ----------------------------------------------------------------------
# 4. Named samples
# ----------------------------------------------------------------------
rest_s = rest_pass - flagged[(5, "Rest")]
conflict_s = simon_pass - flagged[(5, "Simon")] - few
conflict_csv = set(pd.read_csv(REPO / "seonwoo_S1-S6_review" / "results" / "features" / "conflict.csv")["subject_id"])
assert conflict_s == conflict_csv, "conflict sample differs from conflict.csv"
behavior = pd.read_csv(REPO / "results" / "features" / "behavior.csv").set_index("subject_id")
beh_ok = set(behavior.index[behavior.notna().all(axis=1)])
sex_ok = set(subj.index[subj["gender"].isin(["F", "M"])])
prediction_s = paired_k5 & conflict_s & beh_ok & sex_ok

# ----------------------------------------------------------------------
# 5. Explanations
# ----------------------------------------------------------------------
E = "explain_phase3_prediction_135"
add(E, "Start: paired after K5 recording QC (Rest and Simon coverage in microstates_task.csv)", paired_k5)
s1 = paired_k5 & conflict_s
add(E, "In conflict.csv (Simon rules, Simon K5 QC, >= 40 trials/condition)", s1, removed=paired_k5 - s1)
s2 = s1 & beh_ok
add(E, "In behavior.csv with complete behavior", s2, removed=s1 - s2)
s3 = s2 & sex_ok
add(E, "Sex recorded as F or M (sex is an M0 covariate)", s3, removed=s2 - s3,
    note="config subjects.clinical.conflicting_sex_values")
add(E, "Phase 3 prediction sample (config phase3.sample: N = 135, 88 PD / 47 control)", s3)
assert len(s3) == 135

E = "explain_p2_8_rest_group_119"
spec = pd.read_csv(REPO / "P2_8_Seonwoo" / "03_results" / "tables" / "p2_8_rest_spectral.csv").set_index("subject_id")
memb = pd.read_csv(REPO / "P2_8_Seonwoo" / "03_results" / "tables" / "p2_8_sample_membership.csv")
p28 = set(memb.query("run == 'primary' and sample == 'Rest_group'").subject_id)
start = set(spec.index)
add(E, "Start: all Rest recordings in P2.8 (p2_8_rest_spectral.csv)", start)
t1 = {s for s in start if spec.loc[s, "rest_recording_qc_pass"]}
add(E, "P2.8 recording QC (>= 60 s usable, nInterp <= 6)", t1, removed=start - t1)
t2 = {s for s in t1 if spec.loc[s, "rest_fit_qc_pass"]}
fails = spec.loc[sorted(t1 - t2), ["rest_fit_r_squared", "rest_fit_mae_log10"]]
add(E, "Spectral fit QC (FOOOF posterior median: finite, R^2 >= 0.90, MAE <= 0.15 log10)", t2,
    removed=t1 - t2,
    note="R^2 / MAE: " + ", ".join(f"{s} {r:.3f}/{e:.3f}" for s, (r, e) in fails.iterrows()))
t3 = t2 - flagged[(5, "Rest")]
add(E, "Rest microstate features present (K5 Rest recording QC)", t3, removed=t2 - t3)
t4 = {s for s in t3 if subj.loc[s, "gender"] in ("F", "M") and pd.notna(subj.loc[s, "age"])}
add(E, "Sex F/M and age present (group_ready in run_p2_8.py)", t4, removed=t3 - t4)
assert t4 == p28, "differs from p2_8_sample_membership.csv"
add(E, "P2.8 Rest_group primary (matches p2_8_sample_membership.csv)", t4,
    removed=rest_s - t4, note="removed = relative to the 148 rest sample")

E = "explain_p2_7_rq3_140"
b6 = pd.read_csv(REPO / "bohyeon 261112" / "results" / "task" / "b6_eeg_features_task.csv")
b6_ids = set(b6.subject_id)
reorg = set(b6.subject_id[b6["reorganization_jsd"].notna()])
add(E, "B6 reorganization rows (Rest and Simon features: the K5 paired sample)", reorg,
    note=f"equals paired after K5 QC: {reorg == paired_k5}")
add(E, "B6 conflict rows (conflict.csv)", b6_ids & conflict_s)
add(E, "B6 subject table = outer join of the two (b6_eeg_features_task.csv)", b6_ids,
    removed=None, note="added beyond the 139 paired: " + ";".join(sorted(b6_ids - reorg)))
simon_feat = set(b6.subject_id[b6["simon_meandur_A"].notna()])
add(E, "N = 140 tests: simon_meandur_A-E, age-adjusted partial Spearman (MoCA, Simon error), all subjects",
    simon_feat,
    note="available-case per feature; Simon features exist for sub-P001 (only its Rest recording "
         "failed K5 QC) and partial Spearman adjusts for age only, so sub-P069 stays. Rest-based "
         "features have 139; group regressions (age + sex) drop sub-P069")
assert len(simon_feat) == 140

# ----------------------------------------------------------------------
# 6. N used in each Rest-only analysis so far (read from result files)
# ----------------------------------------------------------------------
R = "rest_only_analyses_so_far"
F = REPO / "results" / "features"
add(R, "Rest subject rules (select_subjects('Rest'))", rest_pass)
add(R, "Rest microstate features K5 (microstates_task.csv): the rest sample", rest_s,
    removed=rest_pass - rest_s)
m4 = pd.read_csv(F / "microstates_task_K4.csv")
add(R, "Rest microstate features K4 (microstates_task_K4.csv)", set(m4.subject_id[m4.rest_cov_A.notna()]),
    removed=flagged[(4, "Rest")])
nb = pd.read_csv(F / "microstates_rest_noblink.csv")
add(R, "Rest no-blink sensitivity (microstates_rest_noblink.csv)", set(nb.subject_id),
    removed=rest_s - set(nb.subject_id), note="drops Rest recordings with nICremoved == 0")
bc = pd.read_csv(F / "microstates_rest_blinkclean.csv")
add(R, "Rest blink-cleaned (microstates_rest_blinkclean.csv)", set(bc.subject_id[bc.rest_cov_A.notna()]))
g6 = pd.read_csv(REPO / "bohyeon 261112" / "results" / "task" / "b6_group_stats_task.csv")
g6 = g6[g6.feature.str.startswith("rest_")]
add(R, "B6 Rest features, PD vs Control regression (age, sex)", n=int(g6.n.max()),
    note=f"Mann-Whitney n PD {int(g6.mw_n_pd.max())} + Control {int(g6.mw_n_control.max())}; "
         "Rest features on the K5 paired sample")
c6 = pd.read_csv(REPO / "bohyeon 261112" / "results" / "task" / "b6_correlations_task.csv")
c6 = c6[c6.feature.str.startswith("rest_")]
for (out, sg), n in c6.groupby(["outcome", "subgroup"]).n.max().items():
    add(R, f"B6 Rest features, partial Spearman with {out} ({sg})", n=int(n))
p27 = pd.read_csv(F / "p2_7_blink_sensitivity.csv")
for src_name in ("RQ1 mixed model", "RQ3 (B6)"):
    d = p27[p27.source == src_name]
    add(R, f"P2.7 {src_name} with blink-cleaned Rest", n=int(d.n_check.max()),
        note=f"range {int(d.n_check.min())}-{int(d.n_check.max())} across tests")
add(R, "P2.8 Rest_group (Rest E PD vs Control, alpha/aperiodic-adjusted, primary)", p28)

# ----------------------------------------------------------------------
# 7. Oddball and Interval Timing (Phase 4a; scripts/p4a_backfit.py)
# ----------------------------------------------------------------------
task_samples = {}
for task, prefix, has_col, status_col in (("Oddball", "oddball", "has_oddball", "trials_oddball"),
                                          ("IntervalTiming", "timing", "has_timing", "trials_timing")):
    T = f"{prefix}_flow"
    t_rules = rules[task.lower()]
    t_all = set(subj.query(t_rules["require"]).index)
    add(T, f"{task} recording ({t_rules['require']})", t_all, removed=set(subj.index) - t_all,
        note="removed = no recording")
    t_qc = pp.qc_table(sorted(t_all), task, cfg)
    t_miss = set(t_qc.index[~t_qc["has_file"]])
    t_status = {s for s in t_all if subj.loc[s, status_col] not in t_rules["allowed_trial_status"]}
    t_interp = set(t_qc.index[t_qc["nInterp"] > max_interp])
    add(T, f"{task}: removed for {status_col} == exclude", removed=t_status)
    add(T, f"{task}: continuous file missing", removed=t_miss)
    add(T, f"{task}: removed for nInterp > {max_interp}", removed=t_interp,
        note=f"max nInterp {t_qc['nInterp'].max():g}")
    t_tab, _ = pp.select_subjects(task, cfg)
    t_pass = t_all - t_status - t_miss - t_interp
    assert t_pass == set(t_tab[idc])
    add(T, f"{task} passing subject rules (select_subjects)", t_pass)
    gq = pd.read_csv(REPO / "results" / "tables" / f"p4a_recording_qc_{prefix}.csv")
    flagged_t = set(gq.loc[gq.excluded, "subject_id"])
    zt = gq[gq.excluded].set_index("subject_id")["gev_z"]
    add(T, f"K5 recording QC: {task} recordings removed", removed=flagged_t,
        note="template GEV with templates_K5.fif, robust z per task < "
             f"{z_cut}; " + ", ".join(f"{s} z = {v:.2f}" for s, v in zt.sort_index().items()))
    t_final = t_pass - flagged_t
    mt = pd.read_csv(REPO / "results" / "features" / f"microstates_{prefix}.csv")
    assert set(mt.subject_id[mt[f"{prefix}_cov_A"].notna()]) == t_final
    add(T, f"{task} final N after K5 QC", t_final)
    add(T, f"{task} and Rest (both after K5 QC): Task - Rest tests", t_final & rest_s)
    t_sex = t_final & sex_ok
    add(T, f"{task} sex-complete: PD - control tests", t_sex, removed=t_final - t_sex,
        note="sex recorded as F or M")
    task_samples[prefix] = t_final

# ----------------------------------------------------------------------
out = pd.DataFrame(rows)
tables = REPO / "results" / "tables"
tables.mkdir(parents=True, exist_ok=True)
out.to_csv(tables / "subject_flow.csv", index=False)

samples = pd.DataFrame({"subject_id": sorted(subj.index)})
for name, ids in (("rest", rest_s), ("paired", paired_k5),
                  ("conflict", conflict_s), ("prediction", prediction_s),
                  ("oddball", task_samples["oddball"]), ("timing", task_samples["timing"])):
    samples[name] = samples.subject_id.isin(ids)
samples.to_csv(tables / "samples.csv", index=False)

pd.set_option("display.max_colwidth", 70, "display.width", 250)
print(out[["section", "step", "n", "groups", "removed_subject_ids"]].to_string())
print(samples[["rest", "paired", "conflict", "prediction"]].sum().to_string())
