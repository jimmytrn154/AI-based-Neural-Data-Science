"""Paired Simon - Rest delta AUC for PD vs control (Dec 9; exploratory, no new models).

For Microstate LogReg, EEGNet and LaBraM: delta AUC = AUC(Simon input) - AUC(Rest input), EEG
alone, same 135 subjects and the same PD folds (results/features/phase3_folds_pd.csv), paired
subject bootstrap (src/evaluation.py paired_delta: 2,000 resamples, random_seed; the same
resamples as every delta in model_comparison_matched.csv).
  EEGNet: repeat 1, from the saved out-of-fold probabilities (mc_eegnet_{simon,rest}_oof.csv).
  Logistic models: repeat 1 and the 20-repeat mean. Their out-of-fold predictions were not saved
  by scripts/model_comparison_matched.py, so they are regenerated here with the same code, folds
  and seed (deterministic), checked against the committed pooled AUCs in
  model_comparison_matched.csv, and saved to results/exploratory/mc_logistic_oof_diagnosis.csv
  (subject_id, model, input, repeat, fold, prob; no labels).

Writes results/exploratory/mc_paired_simon_rest.csv. Run from the repo root:
  python scripts/mc_paired_simon_rest.py
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import numpy as np
import pandas as pd

import model_comparison_matched as mc
from src import evaluation as ev

T, SAMPLE = "diagnosis", "all"
sid = mc.SAMPLE_IDS[SAMPLE]
folds = pd.read_csv(mc.FEAT / mc.FOLD_FILE[(T, SAMPLE)])
y = mc.Y[T].loc[sid]
yv = y.to_numpy()
ref = pd.read_csv(mc.EXPL / "model_comparison_matched.csv")
ref = ref[(ref.target == T) & (ref["sample"] == SAMPLE) & (ref.analysis == "EEG alone vs baseline")]


def committed(model, input_, folds_label):
    return ref[(ref.model == model) & (ref.input == input_) & (ref.folds == folds_label)].auc_pooled.item()


oof, long = {}, []
for model, input_, cols, pca_cols, msample, _ in mc.LOGISTIC:
    if model not in ("Microstate LogReg", "LaBraM") or input_ not in ("Rest", "Simon"):
        continue
    p, fid = mc.run_cv(sid, folds, mc.data, y, cols, pca_cols, False)
    for fl, sl in (("repeat 1", slice(0, 1)), ("20-repeat mean", slice(None))):
        est, _, _ = ev.bootstrap_mean_auc(yv, p[sl], mc.SEED, n_boot=10)
        assert abs(est - committed(model, input_, fl)) < 1e-12, (model, input_, fl, est)
    oof[(model, input_)] = (p, fid)
    for r in range(p.shape[0]):
        long.append(pd.DataFrame({"subject_id": sid, "model": model, "input": input_, "repeat": r + 1,
                                  "fold": fid[r], "prob": p[r]}))
    print(f"{model} {input_}: regenerated, pooled AUCs match model_comparison_matched.csv", flush=True)
pd.concat(long).to_csv(mc.EXPL / "mc_logistic_oof_diagnosis.csv", index=False)

f1 = folds[folds.repeat == 1].set_index("subject_id").loc[sid, "fold"].to_numpy()
for input_ in ("Rest", "Simon"):
    e = pd.read_csv(mc.EXPL / f"mc_eegnet_{input_.lower()}_oof.csv")
    e = e[e.target == T].set_index("subject_id").loc[sid]
    assert (e["fold"].to_numpy() == f1).all()
    oof[("EEGNet", input_)] = (e["prob"].to_numpy()[None, :], f1[None, :])

rows = []
for model in ("Microstate LogReg", "EEGNet", "LaBraM"):
    (ps, fs), (pr, fr) = oof[(model, "Simon")], oof[(model, "Rest")]
    assert (fs == fr).all()
    labels = [("repeat 1", slice(0, 1))] + ([("20-repeat mean", slice(None))] if ps.shape[0] > 1 else [])
    for fl, sl in labels:
        a_s = ev.bootstrap_mean_auc(yv, ps[sl], mc.SEED, n_boot=10)[0]
        a_r = ev.bootstrap_mean_auc(yv, pr[sl], mc.SEED, n_boot=10)[0]
        d = ev.paired_delta(yv, ps[sl], pr[sl], mc.SEED, fold_ids=fs[sl])
        rows.append({"target": T, "n": len(yv), "n_pos": int(yv.sum()), "model": model, "folds": fl,
                     "auc_simon": a_s, "auc_rest": a_r, "delta_simon_minus_rest": d["delta"],
                     "delta_ci_low": d["ci_low"], "delta_ci_high": d["ci_high"],
                     "delta_within_fold": d["delta_within_fold"]})
        print(f"{model:18s} {fl:15s} Simon {a_s:.3f}  Rest {a_r:.3f}  delta {d['delta']:+.3f} "
              f"[{d['ci_low']:+.3f}, {d['ci_high']:+.3f}]  within-fold {d['delta_within_fold']:+.3f}")
pd.DataFrame(rows).to_csv(mc.EXPL / "mc_paired_simon_rest.csv", index=False)
print("wrote results/exploratory/mc_paired_simon_rest.csv and mc_logistic_oof_diagnosis.csv")
