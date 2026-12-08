"""Shared cross-validation folds and AUC evaluation (config.yaml -> evaluation_v2, Dec 9).

Two quantities are reported for every model from now on:

* pooled out-of-fold AUC: one AUC over all subjects' out-of-fold probabilities of a repeat
  (repeat 1 with a subject-bootstrap 95% CI; mean and range over repeats). Pooling mixes
  predictions from models fitted on different training folds, so it is biased down when
  folds differ in class balance (docs/diagnostics/moca_failure.md);
* mean within-fold AUC: AUC inside each test fold, averaged over repeat x fold. Immune to
  between-fold calibration shifts, noisier per fold.

Import from the repo root:  from src import evaluation as ev
"""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import RepeatedStratifiedKFold

N_SPLITS, N_REPEATS, N_BOOT = 5, 20, 2000


def make_folds(subject_ids, y, seed, n_splits=N_SPLITS, n_repeats=N_REPEATS):
    """Repeated stratified K-fold over ``subject_ids`` stratified on ``y``.

    Same call as scripts/phase3_inputs.py, so for the 135 Phase 3 subjects and the MoCA
    target it reproduces results/features/phase3_folds.csv exactly. ``subject_ids`` must be
    sorted the way the caller wants the split to see them (phase3 used sorted ids).
    Returns a DataFrame subject_id, repeat (1..n_repeats), fold (1..n_splits); no labels.
    """
    ids = np.asarray(subject_ids)
    y = np.asarray(y)
    assert len(ids) == len(y) and len(set(ids)) == len(ids)
    rskf = RepeatedStratifiedKFold(n_splits=n_splits, n_repeats=n_repeats, random_state=seed)
    rows = []
    for i, (_, test) in enumerate(rskf.split(np.zeros(len(y)), y)):
        rep, fold = i // n_splits + 1, i % n_splits + 1
        rows.extend({"subject_id": ids[j], "repeat": rep, "fold": fold} for j in test)
    return pd.DataFrame(rows).sort_values(["repeat", "fold", "subject_id"]).reset_index(drop=True)


def fold_balance(folds, y):
    """Per (repeat, fold): n, n_pos, fraction positive. ``y``: Series indexed by subject_id."""
    d = folds.assign(y=y.loc[folds.subject_id].to_numpy())
    b = d.groupby(["repeat", "fold"]).y.agg(n="size", n_pos="sum").reset_index()
    b["frac_pos"] = b.n_pos / b.n
    return b


def check_folds(folds, subject_ids, y, n_splits=N_SPLITS, n_repeats=N_REPEATS):
    """Raise AssertionError unless every subject is tested once per repeat and folds are
    stratified (positives per fold within 1 of each other in every repeat)."""
    ids = set(subject_ids)
    assert set(folds.subject_id) == ids
    assert folds.repeat.nunique() == n_repeats and folds.fold.nunique() == n_splits
    assert folds.groupby(["repeat", "subject_id"]).size().eq(1).all()
    assert folds.groupby("repeat").subject_id.nunique().eq(len(ids)).all()
    b = fold_balance(folds, y)
    spread = b.groupby("repeat").n_pos.agg(lambda s: s.max() - s.min())
    assert (spread <= 1).all(), "folds not stratified on this target"
    return b


def _auc(y, p):
    y = np.asarray(y)
    return roc_auc_score(y, p) if 0 < y.sum() < len(y) else np.nan


def bootstrap_auc_ci(y, p, seed, n_boot=N_BOOT, level=0.95):
    """Percentile CI of the AUC over subject bootstrap resamples (one-class resamples redrawn)."""
    y, p = np.asarray(y), np.asarray(p)
    rng, out = np.random.default_rng(seed), []
    while len(out) < n_boot:
        i = rng.integers(0, len(y), len(y))
        if y[i].min() != y[i].max():
            out.append(roc_auc_score(y[i], p[i]))
    a = (1 - level) / 2 * 100
    return float(np.percentile(out, a)), float(np.percentile(out, 100 - a))


def evaluate(y, oof, fold_ids, seed, n_boot=N_BOOT):
    """Pooled and within-fold AUC of out-of-fold probabilities.

    y        : (n,) 0/1 labels, in the column order of ``oof``
    oof      : (n_repeats, n) out-of-fold probabilities; row 0 is repeat 1
    fold_ids : (n_repeats, n) test-fold number of each subject in each repeat
    Returns a dict: n, n_pos, n_repeats,
      auc_pooled_rep1, auc_pooled_rep1_ci_low/high (bootstrap over subjects),
      auc_pooled_mean, auc_pooled_min, auc_pooled_max (over repeats),
      auc_within_fold_mean, auc_within_fold_sd, auc_within_fold_rep1 (over folds),
      n_folds_within (folds with both classes).
    The AUC of repeat-averaged probabilities is deliberately not returned.
    """
    y = np.asarray(y).astype(int)
    oof, fold_ids = np.atleast_2d(oof), np.atleast_2d(fold_ids)
    assert oof.shape == fold_ids.shape and oof.shape[1] == len(y)
    assert not np.isnan(oof).any()
    pooled = np.array([_auc(y, o) for o in oof])
    within, within_r1 = [], []
    for r in range(oof.shape[0]):
        for k in np.unique(fold_ids[r]):
            m = fold_ids[r] == k
            a = _auc(y[m], oof[r, m])
            if not np.isnan(a):
                within.append(a)
                if r == 0:
                    within_r1.append(a)
    lo, hi = bootstrap_auc_ci(y, oof[0], seed, n_boot)
    return {"n": len(y), "n_pos": int(y.sum()), "n_repeats": oof.shape[0],
            "auc_pooled_rep1": float(pooled[0]), "auc_pooled_rep1_ci_low": lo,
            "auc_pooled_rep1_ci_high": hi, "auc_pooled_mean": float(np.nanmean(pooled)),
            "auc_pooled_min": float(np.nanmin(pooled)), "auc_pooled_max": float(np.nanmax(pooled)),
            "auc_within_fold_mean": float(np.mean(within)),
            "auc_within_fold_sd": float(np.std(within, ddof=1)) if len(within) > 1 else np.nan,
            "auc_within_fold_rep1": float(np.mean(within_r1)) if within_r1 else np.nan,
            "n_folds_within": len(within)}


def _auc_rows(y, P):
    """Rank (Mann-Whitney) AUC of every row of P against y; ties get average ranks."""
    from scipy.stats import rankdata
    r = rankdata(P, axis=1)
    pos = y == 1
    n1, n0 = pos.sum(), (~pos).sum()
    return (r[:, pos].sum(1) - n1 * (n1 + 1) / 2) / (n1 * n0)


def _boot_indices(y, seed, n_boot=N_BOOT):
    """The subject resamples used by every bootstrap below (one-class resamples redrawn), so
    all models of one target and sample share them."""
    rng, out = np.random.default_rng(seed), []
    while len(out) < n_boot:
        i = rng.integers(0, len(y), len(y))
        if y[i].min() != y[i].max():
            out.append(i)
    return out


def bootstrap_mean_auc(y, oof, seed, n_boot=N_BOOT, level=0.95):
    """Pooled AUC averaged over the rows (repeats) of ``oof``, with a subject-bootstrap CI.
    One row (repeat 1) gives the same quantity as ``bootstrap_auc_ci``."""
    y, oof = np.asarray(y).astype(int), np.atleast_2d(oof)
    est = float(_auc_rows(y, oof).mean())
    b = [_auc_rows(y[i], oof[:, i]).mean() for i in _boot_indices(y, seed, n_boot)]
    a = (1 - level) / 2 * 100
    return est, float(np.percentile(b, a)), float(np.percentile(b, 100 - a))


def paired_delta(y, oof_a, oof_b, seed, fold_ids=None, n_boot=N_BOOT, level=0.95):
    """Delta AUC = AUC(a) - AUC(b) of two models on the SAME subjects and folds.

    Pooled AUC per repeat, averaged over repeats (rows); 95% CI from a paired subject bootstrap
    (one resample drawn for both models and all repeats). With ``fold_ids`` also the mean
    within-fold delta (point estimate). Returns dict delta, ci_low, ci_high, delta_within_fold.
    """
    y = np.asarray(y).astype(int)
    A, B = np.atleast_2d(oof_a), np.atleast_2d(oof_b)
    assert A.shape == B.shape and A.shape[1] == len(y)
    est = float((_auc_rows(y, A) - _auc_rows(y, B)).mean())
    b = [(_auc_rows(y[i], A[:, i]) - _auc_rows(y[i], B[:, i])).mean() for i in _boot_indices(y, seed, n_boot)]
    a = (1 - level) / 2 * 100
    out = {"delta": est, "ci_low": float(np.percentile(b, a)), "ci_high": float(np.percentile(b, 100 - a)),
           "delta_within_fold": np.nan}
    if fold_ids is not None:
        F = np.atleast_2d(fold_ids)
        d = []
        for r in range(A.shape[0]):
            for k in np.unique(F[r]):
                m = F[r] == k
                if 0 < y[m].sum() < m.sum():
                    d.append(roc_auc_score(y[m], A[r, m]) - roc_auc_score(y[m], B[r, m]))
        out["delta_within_fold"] = float(np.mean(d))
    return out


def oof_arrays(folds, subject_ids, preds):
    """Arrange long-format predictions into evaluate() inputs.

    folds : DataFrame subject_id, repeat, fold;  preds : DataFrame subject_id, repeat, prob.
    Returns oof, fold_ids with shape (n_repeats, n) in the order of ``subject_ids``.
    """
    reps = sorted(preds.repeat.unique())
    p = preds.pivot(index="repeat", columns="subject_id", values="prob").loc[reps, list(subject_ids)]
    f = folds[folds.repeat.isin(reps)].pivot(index="repeat", columns="subject_id", values="fold").loc[reps, list(subject_ids)]
    return p.to_numpy(float), f.to_numpy(int)
