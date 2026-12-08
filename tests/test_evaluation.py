"""Tests for src/evaluation.py (evaluation_v2). Run: python -m pytest tests/test_evaluation.py"""
import numpy as np
import pandas as pd
import pytest

from src import evaluation as ev


def _toy(n=60, pos=24, seed=0):
    ids = [f"sub-X{i:03d}" for i in range(n)]
    y = pd.Series(np.r_[np.ones(pos, int), np.zeros(n - pos, int)], index=ids)
    return ids, y.sample(frac=1, random_state=seed)


def test_make_folds_stratified_and_complete():
    ids, y = _toy()
    f = ev.make_folds(sorted(ids), y.loc[sorted(ids)], seed=42)
    b = ev.check_folds(f, ids, y)
    assert len(f) == 60 * 20 and b.n_pos.between(4, 5).all()
    assert list(f.columns) == ["subject_id", "repeat", "fold"]


def test_check_folds_rejects_unstratified():
    ids, y = _toy()
    f = ev.make_folds(sorted(ids), np.zeros(60, int) + (np.arange(60) % 2), seed=1)  # other target
    with pytest.raises(AssertionError):
        ev.check_folds(f, ids, y)


def test_perfect_and_constant_scores():
    ids, y = _toy()
    f = ev.make_folds(ids, y.loc[ids], seed=42)
    fid = f.pivot(index="repeat", columns="subject_id", values="fold").loc[:, ids].to_numpy()
    yv = y.loc[ids].to_numpy()
    r = ev.evaluate(yv, np.tile(yv.astype(float), (20, 1)), fid, seed=0, n_boot=200)
    assert r["auc_pooled_rep1"] == 1 and r["auc_within_fold_mean"] == 1 and r["n_folds_within"] == 100
    assert "auc_repeat_averaged" not in " ".join(r)


def test_between_fold_shift_hurts_pooled_not_within():
    """A per-fold offset anti-correlated with fold prevalence (the v1 artifact) lowers the
    pooled AUC but leaves the within-fold AUC unchanged."""
    rng = np.random.default_rng(0)
    n = 100
    y = rng.integers(0, 2, n)
    fid = np.repeat(np.arange(1, 6), 20)[None, :]
    score = 0.3 * y + rng.normal(0, 1, n)
    prev = np.array([y[fid[0] == k].mean() for k in range(1, 6)])
    shifted = score - 5 * prev[fid[0] - 1]
    a = ev.evaluate(y, score[None, :], fid, seed=0, n_boot=100)
    b = ev.evaluate(y, shifted[None, :], fid, seed=0, n_boot=100)
    assert b["auc_within_fold_mean"] == pytest.approx(a["auc_within_fold_mean"])
    assert b["auc_pooled_rep1"] < a["auc_pooled_rep1"]


def test_oof_arrays_roundtrip():
    ids, y = _toy(n=20, pos=8)
    f = ev.make_folds(ids, y.loc[ids], seed=3, n_repeats=2)
    preds = f.assign(prob=np.linspace(0, 1, len(f)))[["subject_id", "repeat", "prob"]]
    oof, fid = ev.oof_arrays(f, ids, preds)
    assert oof.shape == fid.shape == (2, 20)
    assert fid[0, 0] == f[(f.repeat == 1) & (f.subject_id == ids[0])].fold.item()
