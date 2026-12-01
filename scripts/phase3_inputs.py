"""P3.1: Phase 3 feature table and CV folds (config.yaml -> phase3, K5 only).

Writes
  results/features/phase3_features.csv  subject_id, target (MoCA < 26 = 1) and the
                                        M1-M3 behavior / EEG features; no group, age,
                                        sex or MoCA columns (join subjects.csv in memory)
  results/features/phase3_folds.csv     subject_id, repeat (1-20), fold (1-5)

Sample: the `prediction` column of results/tables/samples.csv (scripts/subject_flow.py).
Stops with an error if any sanity check fails.

Run from the repo root:  python scripts/phase3_inputs.py
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

import numpy as np
import pandas as pd
from sklearn.model_selection import RepeatedStratifiedKFold

from src import io as pio

cfg = pio.load_config()
SEED = cfg["random_seed"]
N_SPLITS, N_REPEATS = 5, 20          # phase3.cv.scheme
MOCA_CUT = 26                        # phase3.target: MoCA < 26 -> 1

# M1-M3 features beyond M0 (phase3.models); M0 (age, sex, group) is joined at model time
FEATURES = ["simon_err_inc", "simon_effect_rt",                       # M1, behavior.csv
            "rest_cov_E", "rest_cov_B",                               # M2, microstates_task.csv
            "simon_minus_rest_cov_E",                                 # M3: simon_cov_E - rest_cov_E
            "simon_conflict_n2_C", "simon_conflict_theta_E"]          # M3, conflict.csv

FEAT = REPO / "results" / "features"
samples = pd.read_csv(REPO / "results" / "tables" / "samples.csv")
ids = sorted(samples.loc[samples["prediction"], "subject_id"])

micro = pd.read_csv(FEAT / "microstates_task.csv").set_index("subject_id")
beh = pd.read_csv(FEAT / "behavior.csv").set_index("subject_id")
conf = pd.read_csv(REPO / "seonwoo_S1-S6_review" / "results" / "features" / "conflict.csv").set_index("subject_id")
moca = pio.load_subjects(cfg).set_index("subject_id")["moca"]

df = pd.DataFrame(index=pd.Index(ids, name="subject_id"))
df["target"] = (moca.loc[ids] < MOCA_CUT).astype(int)
df["simon_err_inc"] = beh.loc[ids, "simon_err_inc"]
df["simon_effect_rt"] = beh.loc[ids, "simon_effect_rt"]
df["rest_cov_E"] = micro.loc[ids, "rest_cov_E"]
df["rest_cov_B"] = micro.loc[ids, "rest_cov_B"]
df["simon_minus_rest_cov_E"] = micro.loc[ids, "simon_cov_E"] - micro.loc[ids, "rest_cov_E"]
df["simon_conflict_n2_C"] = conf.loc[ids, "simon_conflict_n2_C"]
df["simon_conflict_theta_E"] = conf.loc[ids, "simon_conflict_theta_E"]

# ---- sanity checks (stop on failure) -----------------------------------
n_imp = int(df["target"].sum())
checks = {
    "N = 135": len(df) == 135,
    "57 impaired / 78 not": (n_imp, len(df) - n_imp) == (57, 78),
    "no missing MoCA": moca.loc[ids].notna().all(),
    "no missing features": df[FEATURES].notna().all().all(),
    "unique subject_id": df.index.is_unique,
}

rskf = RepeatedStratifiedKFold(n_splits=N_SPLITS, n_repeats=N_REPEATS, random_state=SEED)
y = df["target"].to_numpy()
rows = []
for i, (_, test) in enumerate(rskf.split(np.zeros(len(y)), y)):
    rep, fold = i // N_SPLITS + 1, i % N_SPLITS + 1
    rows.extend({"subject_id": df.index[j], "repeat": rep, "fold": fold} for j in test)
folds = pd.DataFrame(rows).sort_values(["repeat", "fold", "subject_id"]).reset_index(drop=True)

per_rep = folds.groupby(["repeat", "subject_id"]).size()
checks["each subject tested exactly once per repeat"] = (
    (per_rep == 1).all() and folds.groupby("repeat").subject_id.nunique().eq(len(df)).all()
    and folds["repeat"].nunique() == N_REPEATS)
fold_pos = folds.merge(df["target"], left_on="subject_id", right_index=True).groupby(["repeat", "fold"]).target
checks["stratified (11-12 impaired per fold)"] = fold_pos.sum().between(11, 12).all()

for name, ok in checks.items():
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
if not all(checks.values()):
    sys.exit("Sanity check failed: nothing written.")

df.reset_index().to_csv(FEAT / "phase3_features.csv", index=False)
folds.to_csv(FEAT / "phase3_folds.csv", index=False)
print(f"wrote phase3_features.csv ({df.shape}) and phase3_folds.csv ({len(folds)} rows)")
print(f"fold sizes: {sorted(folds.groupby(['repeat', 'fold']).size().unique())}")
