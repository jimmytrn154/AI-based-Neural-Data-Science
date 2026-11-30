"""Reproduce P2.3 from the included inputs. No raw EEG or internet is needed.

Run: python 02_code/run_p2_3.py --output-dir reproduced_results
All settings are read from analysis_plan.json. Never select windows from results.
"""
from __future__ import annotations
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import argparse, hashlib, json, platform, sys, time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import scipy
from transition_core import (METRICS, observed_counts, expected_counts, run_blocks,
    e_origins, row_probabilities, metric_vector, expectation_for_counts,
    completion_counts, signflip_max_t, bootstrap_mean_ci)

ROOT = Path(__file__).resolve().parents[1]
STATES = list("ABCDE")
CONDITIONS = ["Congruent", "Incongruent"]

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
def div(a,b): return float(a/b) if b > 0 else np.nan

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=ROOT / "03_results")
    args = parser.parse_args()
    out = args.output_dir.resolve()
    tables, validation, intermediate = (out/x for x in ["tables", "validation", "intermediate"])
    for d in [tables, validation, intermediate]: d.mkdir(parents=True, exist_ok=True)
    plan_path = Path(__file__).with_name("analysis_plan.json")
    plan = json.loads(plan_path.read_text())
    plan_hash = sha(plan_path)
    start = time.time()
    inputs = ROOT / "01_data"
    manifest = pd.read_csv(inputs / "input_manifest.csv").sort_values("subject_id").reset_index(drop=True)
    baseline = pd.read_csv(inputs / "previous_extraction" / "transition_probabilities.csv")
    baseline_metrics = pd.read_csv(inputs / "previous_extraction" / "condition_metrics.csv")
    ids = manifest.subject_id.tolist()
    assert len(ids) == plan["n_subjects_expected"]
    assert manifest.n_trials.sum() == plan["n_trials_expected"]
    windows = list(plan["windows_ms"])
    base_lookup = baseline.set_index(["subject_id","condition","window","from_state","to_state"])
    run_lookup = baseline_metrics.set_index(["subject_id","condition","window","state"])
    vectors = np.full((len(ids),2,2,len(METRICS)),np.nan)
    balanced_vectors = np.full_like(vectors, np.nan)
    details, origins, qc, raw_checks = [], [], [], []
    patterns = Counter()
    trial_store = {k: [] for k in ["subject_index","trial_row_zero_based","condition","window_index","observed","expected"]}
    original_max_probability_error = 0.0
    original_cells_checked = 0
    run_counts_checked = 0
    total_trial_windows = 0
    origin_labels = ["A","B","C","D","window_start","after_unlabeled"]
    for si, record in manifest.iterrows():
        sid = record.subject_id
        f = inputs / record.input_path
        assert sha(f) == record.input_npz_sha256, f"Checksum mismatch: {sid}"
        with np.load(f,allow_pickle=False) as d:
            labels = d["labels_full"]
            times = d["times_ms_full"]
            condition = d["trial_condition"]
            trial_rows = d["trial_row_zero_based"]
            assert str(d["subject_id"]) == sid
            assert np.array_equal(d["state_names"],STATES)
        # Reproduce ALL three historical windows independently from adjacent samples.
        for window,(lo,hi) in plan["qc_windows_ms"].items():
            y = labels[:,(times >= lo-1e-7) & (times <= hi+1e-7)]
            for ci,cond_name in enumerate(CONDITIONS):
                selected = y[condition == ci+1]
                counts = sum((observed_counts(t) for t in selected),np.zeros((5,5),dtype=int))
                prob = row_probabilities(counts)
                for a in range(5):
                    for b in range(5):
                        prev = base_lookup.loc[(sid,cond_name,window,STATES[a],STATES[b])]
                        assert int(prev.n_transitions) == counts[a,b]
                        assert int(prev.n_outgoing_from_state) == counts[a].sum()
                        assert np.isnan(prev.transition_probability) == np.isnan(prob[a,b])
                        if np.isfinite(prob[a,b]):
                            original_max_probability_error = max(original_max_probability_error,abs(prev.transition_probability-prob[a,b]))
                        original_cells_checked += 1
        for wi,(window,(lo,hi)) in enumerate(plan["windows_ms"].items()):
            mask = (times >= lo-1e-7) & (times <= hi+1e-7)
            y = labels[:,mask]
            obs = np.zeros((len(y),5,5),dtype=np.int16)
            exp = np.zeros((len(y),5,5),dtype=float)
            org = np.zeros((len(y),6),dtype=np.int16)
            runs = np.zeros((len(y),5),dtype=np.int16)
            for ti,trial in enumerate(y):
                obs[ti] = observed_counts(trial)
                org[ti] = e_origins(trial)
                # Independent run-level counting also checks every sample-based matrix.
                run_matrix = np.zeros((5,5),dtype=int)
                for block in run_blocks(trial):
                    count_tuple = tuple(int(v) for v in np.bincount(block,minlength=5))
                    patterns[count_tuple] += 1
                    exp[ti] += expectation_for_counts(count_tuple)
                    runs[ti] += count_tuple
                    for a,b in zip(block[:-1],block[1:]): run_matrix[a,b] += 1
                assert np.array_equal(obs[ti],run_matrix)
                assert np.isclose(exp[ti].sum(),obs[ti].sum(),atol=1e-10)
                assert org[ti].sum() == runs[ti,4]
                assert np.array_equal(org[ti,:4],obs[ti,:4,4])
            total_trial_windows += len(y)
            trial_store["subject_index"].append(np.full(len(y),si,dtype=np.int16))
            trial_store["trial_row_zero_based"].append(trial_rows.astype(np.int16))
            trial_store["condition"].append(condition.astype(np.int8))
            trial_store["window_index"].append(np.full(len(y),wi,dtype=np.int8))
            trial_store["observed"].append(obs)
            trial_store["expected"].append(exp)
            for ci,cond_name in enumerate(CONDITIONS):
                selected = condition == ci+1
                o,e,g = obs[selected].sum(axis=0), exp[selected].sum(axis=0), org[selected].sum(axis=0)
                rr = runs[selected].sum(axis=0)
                for st in range(5):
                    prior = run_lookup.loc[(sid,cond_name,window,STATES[st])]
                    assert int(prior.n_observed_runs) == rr[st]
                    run_counts_checked += 1
                total = o.sum()
                assert total > 0
                vectors[si,ci,wi] = metric_vector(o,e)
                op,ep = row_probabilities(o),row_probabilities(e)
                for a in range(5):
                    for b in range(5):
                        details.append({"subject_id":sid,"condition":cond_name,"window":window,
                            "from_state":STATES[a],"to_state":STATES[b],
                            "n_trials":int(selected.sum()),"observed_count":int(o[a,b]),
                            "exact_expected_count":float(e[a,b]),"n_outgoing_from_state":int(o[a].sum()),
                            "expected_outgoing_count":float(e[a].sum()),"total_transitions":int(total),
                            "observed_probability":op[a,b],"expected_probability_ratio_of_counts":ep[a,b],
                            "observed_share":o[a,b]/total,"expected_share":e[a,b]/total,
                            "excess_share":(o[a,b]-e[a,b])/total})
                for gi, origin in enumerate(origin_labels):
                    origins.append({"subject_id":sid,"condition":cond_name,"window":window,
                        "origin":origin,"n_E_runs":int(g.sum()),"n_known_entries_to_E":int(g[:4].sum()),
                        "count":int(g[gi]),"share_of_all_E_runs":div(g[gi],g.sum()),
                        "share_of_known_entries_to_E":div(g[gi],g[:4].sum()) if gi<4 else np.nan})
                qc.append({"subject_id":sid,"condition":cond_name,"window":window,
                    "requested_start_ms":lo,"requested_end_ms":hi,
                    "actual_start_ms":float(times[mask][0]),"actual_end_ms":float(times[mask][-1]),
                    "samples_per_trial":int(mask.sum()),"n_trials":int(selected.sum()),
                    "n_valid_samples":int((y[selected]>=0).sum()),"n_unlabeled_samples":int((y[selected]<0).sum()),
                    "total_transitions":int(total),"outgoing_C":int(o[2].sum()),"outgoing_E":int(o[4].sum()),
                    "E_runs":int(g.sum()),"known_entries_to_E":int(g[:4].sum()),
                    "window_initial_E_runs":int(g[4]),"E_after_unlabeled_runs":int(g[5])})
            # Planned equal-trial-count sensitivity; selection uses no EEG result values.
            rng = np.random.default_rng(plan["seed"] + 10000 + si*2 + wi)
            indices = [np.flatnonzero(condition == c) for c in [1,2]]
            n_bal = min(map(len,indices))
            acc = np.zeros((2,2),dtype=float)
            for repeat in range(plan["n_trial_balance_repeats"]):
                for ci,idx in enumerate(indices):
                    chosen = idx if len(idx)==n_bal else rng.choice(idx,n_bal,replace=False)
                    acc[ci] += metric_vector(obs[chosen].sum(axis=0),exp[chosen].sum(axis=0))[:2]
            balanced_vectors[si,:,wi,:2] = acc/plan["n_trial_balance_repeats"]
        if (si+1)%20==0 or si+1==len(ids): print(f"Validated and analyzed labels: {si+1}/{len(ids)}",flush=True)
    assert original_max_probability_error < 1e-12
    assert original_cells_checked == len(baseline)
    pd.DataFrame(details).to_csv(tables/"p2_3_transition_details.csv",index=False)
    pd.DataFrame(origins).to_csv(tables/"p2_3_E_origins.csv",index=False)
    pd.DataFrame(qc).to_csv(tables/"p2_3_subject_qc.csv",index=False)
    flat_names = [(w,m) for w in windows for m in METRICS]
    con,inc = vectors[:,0].reshape(len(ids),-1),vectors[:,1].reshape(len(ids),-1)
    delta = inc-con
    wide = {"subject_id":ids}
    for j,(w,m) in enumerate(flat_names):
        wide[f"simon_{w}_con_{m}"] = con[:,j]
        wide[f"simon_{w}_inc_{m}"] = inc[:,j]
        wide[f"simon_{w}_delta_{m}"] = delta[:,j]
    pd.DataFrame(wide).to_csv(tables/"p2_3_ce_transitions.csv",index=False)
    # Per-trial matrices are a transparent handoff for alternative nulls/P2.4.
    np.savez_compressed(intermediate/"trial_transition_counts.npz",
        subject_ids=np.array(ids),window_names=np.array(windows),state_names=np.array(STATES),
        **{k:np.concatenate(v) for k,v in trial_store.items()})
    null_records=[]
    for counts,n_blocks in sorted(patterns.items(),key=lambda kv:(sum(kv[0]),kv[0])):
        n_orders,_ = completion_counts(counts,-1)
        ex = expectation_for_counts(counts)
        null_records.append({**{f"n_runs_{s}":counts[i] for i,s in enumerate(STATES)},
            "n_observed_blocks":n_blocks,"n_valid_orders":n_orders,"n_transitions_per_block":sum(counts)-1,
            **{f"expected_{a}_to_{b}":ex[i,j] for i,a in enumerate(STATES) for j,b in enumerate(STATES)}})
    pd.DataFrame(null_records).to_csv(validation/"exact_null_patterns.csv",index=False)
    primary_idx = [j for j,(_,m) in enumerate(flat_names) if m.startswith("excess_share")]
    secondary_idx = [j for j in range(len(flat_names)) if j not in primary_idx]
    family_samples={}
    null_distributions={}
    def family(name,index,c,i,offset,filename):
        x=i[:,index]-c[:,index]
        mask=np.isfinite(x).all(axis=1)
        x=x[mask]
        valid_ids=np.array(ids)[mask].tolist()
        family_samples[name]={"n":len(x),"included_subject_ids":valid_ids,"excluded_subject_ids":np.array(ids)[~mask].tolist()}
        t,p,padj,null=signflip_max_t(x,plan["n_signflips"],np.random.default_rng(plan["seed"]+offset))
        ci=bootstrap_mean_ci(x,plan["n_bootstraps"],np.random.default_rng(plan["seed"]+offset+100))
        rows=[]
        for k,j in enumerate(index):
            window,metric=flat_names[j]
            dx=x[:,k]
            rows.append({"family":name,"window":window,"metric":metric,"n":len(dx),
                "n_available_individually":int(np.isfinite(i[:,j]-c[:,j]).sum()),
                "mean_congruent":float(c[mask,j].mean()),"mean_incongruent":float(i[mask,j].mean()),
                "mean_difference":float(dx.mean()),"mean_difference_pp":float(dx.mean()*100),
                "ci95_low_pp":float(ci[0,k]*100),"ci95_high_pp":float(ci[1,k]*100),
                "cohen_dz":float(dx.mean()/dx.std(ddof=1)) if dx.std(ddof=1)>0 else np.nan,
                "t":t[k],"p_signflip":p[k],"p_fwer_maxT":padj[k],"family_tests":len(index),
                "n_permutations":plan["n_signflips"],"significant_fwer_05":bool(padj[k]<0.05)})
        result=pd.DataFrame(rows)
        result.to_csv(tables/filename,index=False)
        null_distributions[name]=null
        print(f"{name}: N={len(x)}, tests={len(index)}, significant={(padj<.05).sum()}",flush=True)
        return result
    primary=family("primary_4",primary_idx,con,inc,1,"p2_3_primary_tests.csv")
    secondary=family("secondary_14",secondary_idx,con,inc,2,"p2_3_secondary_tests.csv")
    global_test=family("global_sensitivity_18",list(range(18)),con,inc,3,"p2_3_global18_sensitivity.csv")
    bc=balanced_vectors[:,0].reshape(len(ids),-1)
    bi=balanced_vectors[:,1].reshape(len(ids),-1)
    balance_test=family("equal_trial_sensitivity_4",primary_idx,bc,bi,4,"p2_3_equal_trial_sensitivity.csv")
    balance_table={"subject_id":ids,"balanced_trials_per_condition":np.minimum(manifest.n_congruent,manifest.n_incongruent)}
    for j in primary_idx:
        w,m=flat_names[j]
        balance_table[f"simon_{w}_delta_{m}"]=bi[:,j]-bc[:,j]
    pd.DataFrame(balance_table).to_csv(tables/"p2_3_equal_trial_subject_features.csv",index=False)
    np.savez_compressed(intermediate/"signflip_maxT_nulls.npz",**null_distributions)
    dump(validation/"analysis_samples.json",family_samples)
    validation_result={"status":"PASS","n_subjects":len(ids),"n_trials":int(manifest.n_trials.sum()),
        "all_input_file_sha256_match":True,"baseline_transition_cells_checked":original_cells_checked,
        "baseline_count_and_denominator_mismatches":0,"max_baseline_probability_error":original_max_probability_error,
        "baseline_observed_run_counts_checked":run_counts_checked,"baseline_run_count_mismatches":0,
        "independent_sample_vs_run_transition_checks":total_trial_windows,
        "exact_null_preserves_total_transitions":True,"exact_null_is_reversal_symmetric":True,
        "E_origin_accounting_passes":True,"primary_subjects":family_samples["primary_4"]["n"],
        "secondary_subjects":family_samples["secondary_14"]["n"],
        "known_undefined_metrics":"See analysis_samples.json and p2_3_subject_qc.csv. Undefined values are not zeros."}
    dump(validation/"validation_summary.json",validation_result)
    run={"status":"PASS","finished_utc":datetime.now(timezone.utc).isoformat(),"elapsed_seconds":time.time()-start,
        "analysis_plan_sha256":plan_hash,"source_code_sha256":{p.name:sha(p) for p in [Path(__file__),Path(__file__).with_name('transition_core.py')]},
        "input_manifest_sha256":sha(inputs/"input_manifest.csv"),
        "environment":{"python":platform.python_version(),"numpy":np.__version__,"pandas":pd.__version__,"scipy":scipy.__version__},
        "n_subjects":len(ids),"n_trials":int(manifest.n_trials.sum()),"family_samples":{k:v["n"] for k,v in family_samples.items()},
        "n_signflips":plan["n_signflips"],"n_bootstraps":plan["n_bootstraps"],"seed":plan["seed"],
        "n_significant_primary":int(primary.significant_fwer_05.sum()),
        "scope":"Pooled within-subject condition differences only. No PD-control or clinical inference.",
        "final_p2_4_validation":"Separate team task; these tests and the null definition are provided for integration and review."}
    dump(out/"analysis_run.json",run)
    print("P2_3_ANALYSIS_PASS",flush=True)
    print(primary[["window","metric","n","mean_difference_pp","p_fwer_maxT"]].to_string(index=False),flush=True)

if __name__ == "__main__": main()
