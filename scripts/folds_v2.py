"""Evaluation v2 folds (config.yaml -> evaluation_v2, Dec 9): stratified on the model's target.

Writes (subject_id, repeat 1-20, fold 1-5; no labels)
  results/features/phase3_folds_pd.csv             135 Phase 3 subjects, stratified on PD (= 1)
  results/features/folds_spectral_qc_moca.csv      110 passing P2.8 QC, stratified on MoCA < 26
  results/features/folds_spectral_qc_diagnosis.csv 110 passing P2.8 QC, stratified on PD
  results/features/folds_within_pd_moca.csv        88 PD of the 135, stratified on MoCA < 26
and prints the class balance per fold. First checks that the shared helper reproduces
results/features/phase3_folds.csv exactly (135, MoCA); stops on any failed check.

Run from the repo root:  python scripts/folds_v2.py
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import pandas as pd

from src import evaluation as ev
from src import io as pio

cfg = pio.load_config()
SEED = cfg["random_seed"]
FEAT = REPO / "results" / "features"
SPEC_FILE = REPO / "P2_8_Seonwoo" / "03_results" / "tables" / "p2_8_rest_spectral.csv"

feat = pd.read_csv(FEAT / "phase3_features.csv").set_index("subject_id")
ids = sorted(feat.index)                                  # phase3_inputs.py splits sorted ids
subj = pio.load_subjects(cfg).set_index("subject_id").loc[ids]
y_moca = feat.loc[ids, "target"].astype(int)
y_pd = subj["group"].map({"PD": 1, "Control": 0}).astype(int)
qc = pd.read_csv(SPEC_FILE).set_index("subject_id").reindex(ids)["rest_analysis_qc_pass"]
assert qc.notna().all()

# 0. the helper reproduces the committed MoCA folds
old = pd.read_csv(FEAT / "phase3_folds.csv")
new = ev.make_folds(ids, y_moca, SEED)
assert new.equals(old[new.columns]), "make_folds does not reproduce phase3_folds.csv"
print("PASS  make_folds reproduces results/features/phase3_folds.csv (135, MoCA) exactly")

qc_ids = [s for s in ids if bool(qc[s])]
pd_ids = [s for s in ids if y_pd[s] == 1]
specs = {
    "phase3_folds_pd": (ids, y_pd, "diagnosis (PD = 1)"),
    "folds_spectral_qc_moca": (qc_ids, y_moca, "MoCA < 26"),
    "folds_spectral_qc_diagnosis": (qc_ids, y_pd, "diagnosis (PD = 1)"),
    "folds_within_pd_moca": (pd_ids, y_moca, "MoCA < 26"),
}
summary = []
for name, (sid, y, tname) in specs.items():
    f = ev.make_folds(sid, y.loc[sid], SEED)
    b = ev.check_folds(f, sid, y.loc[sid])
    f.to_csv(FEAT / f"{name}.csv", index=False)
    yy = y.loc[sid]
    print(f"\n{name}.csv: n = {len(sid)}, positives = {int(yy.sum())} ({yy.mean():.2f}), target {tname}")
    print(f"  per fold over 100 folds: n {b.n.min()}-{b.n.max()}, positives {b.n_pos.min()}-{b.n_pos.max()}, "
          f"fraction {b.frac_pos.min():.2f}-{b.frac_pos.max():.2f}")
    print("  repeat 1:  " + "  ".join(f"fold {r.fold}: {r.n_pos}/{r.n}" for r in b[b.repeat == 1].itertuples()))
    summary.append({"file": f"{name}.csv", "target": tname, "n": len(sid), "n_pos": int(yy.sum()),
                    "fold_n": f"{b.n.min()}-{b.n.max()}", "fold_pos": f"{b.n_pos.min()}-{b.n_pos.max()}",
                    "fold_frac": f"{b.frac_pos.min():.2f}-{b.frac_pos.max():.2f}"})

# for contrast: the restricted v1 folds these replace
print("\nv1 folds these replace (135 MoCA folds restricted / reused):")
for label, sid, y in (("PD target on phase3_folds", ids, y_pd), ("spectral QC 110, MoCA", qc_ids, y_moca),
                      ("spectral QC 110, PD", qc_ids, y_pd), ("within PD, MoCA", pd_ids, y_moca)):
    b = ev.fold_balance(old[old.subject_id.isin(sid)], y.loc[sid])
    print(f"  {label}: per fold n {b.n.min()}-{b.n.max()}, positives {b.n_pos.min()}-{b.n_pos.max()}, "
          f"fraction {b.frac_pos.min():.2f}-{b.frac_pos.max():.2f}")
print()
print(pd.DataFrame(summary).to_string(index=False))
