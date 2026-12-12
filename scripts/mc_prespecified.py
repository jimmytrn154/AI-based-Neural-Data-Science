"""Head-to-head of the two pre-specified models on evaluation v2 (Dec 9; no new models).

delta AUC = EEGNet (Simon, v2, 62 ch) - EEG_LogReg (Microstate LogReg, Rest + Simon), EEG alone,
repeat 1, same 135 subjects and folds per target (MoCA: phase3_folds.csv; PD: phase3_folds_pd.csv),
paired subject bootstrap (src/evaluation.py paired_delta; same resamples as
model_comparison_matched.csv). Replaces the v1 value (+0.004 [-0.130, +0.135], MoCA).
  EEGNet: saved out-of-fold probabilities (results/exploratory/mc_eegnet_simon_oof.csv).
  EEG_LogReg: repeat-1 out-of-fold predictions regenerated with the code, folds and seed of
  scripts/model_comparison_matched.py (asserted identical to its committed pooled AUC).

Writes results/exploratory/mc_prespecified_delta.csv. Run from the repo root:
  python scripts/mc_prespecified.py
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import pandas as pd

import model_comparison_matched as mc
from src import evaluation as ev

ref = pd.read_csv(mc.EXPL / "model_comparison_matched.csv")
eegnet = pd.read_csv(mc.EXPL / "mc_eegnet_simon_oof.csv")
cols = next(c for m, i, c, *_ in mc.LOGISTIC if m == "Microstate LogReg" and i == "Rest + Simon")
rows = []
for t in ("moca", "diagnosis"):
    sid = mc.SAMPLE_IDS["all"]
    folds = pd.read_csv(mc.FEAT / mc.FOLD_FILE[(t, "all")])
    y = mc.Y[t].loc[sid]
    yv = y.to_numpy()
    lr, fid = mc.run_cv(sid, folds, mc.data, y, cols, repeats=[1])
    r = ref[(ref.target == t) & (ref["sample"] == "all") & (ref.model == "Microstate LogReg")
            & (ref.input == "Rest + Simon") & (ref.analysis == "EEG alone vs baseline") & (ref.folds == "repeat 1")]
    a_lr = ev.bootstrap_mean_auc(yv, lr, mc.SEED, n_boot=10)[0]
    assert abs(a_lr - r.auc_pooled.item()) < 1e-12
    e = eegnet[eegnet.target == t].set_index("subject_id").loc[sid]
    assert (e["fold"].to_numpy() == fid[0]).all()
    en = e["prob"].to_numpy()[None, :]
    a_en = ev.bootstrap_mean_auc(yv, en, mc.SEED, n_boot=10)[0]
    d = ev.paired_delta(yv, en, lr, mc.SEED, fold_ids=fid)
    rows.append({"target": t, "n": len(yv), "n_pos": int(yv.sum()), "folds": "repeat 1",
                 "auc_eegnet_simon": a_en, "auc_eeg_logreg": a_lr, "delta_eegnet_minus_logreg": d["delta"],
                 "delta_ci_low": d["ci_low"], "delta_ci_high": d["ci_high"], "delta_within_fold": d["delta_within_fold"]})
    print(f"{t:9s} EEGNet Simon {a_en:.3f}  EEG_LogReg {a_lr:.3f}  delta {d['delta']:+.3f} "
          f"[{d['ci_low']:+.3f}, {d['ci_high']:+.3f}]  within-fold {d['delta_within_fold']:+.3f}")
pd.DataFrame(rows).to_csv(mc.EXPL / "mc_prespecified_delta.csv", index=False)
print("wrote results/exploratory/mc_prespecified_delta.csv")
