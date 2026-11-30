"""Trial-boundary-safe transitions and an exact conditional run-order expectation.

The expectation is uniform over all distinct permutations of the run-state
multiset with no equal adjacent labels. It is computed separately for each
contiguous valid block of each trial-window. No state or trial is pooled before
constructing the expectation. See METHODS_EN.md for the estimand and limitations.
"""
from functools import lru_cache
import numpy as np

K = 5

def observed_counts(labels):
    labels = np.asarray(labels)
    a, b = labels[:-1], labels[1:]
    good = (a >= 0) & (b >= 0) & (a != b)
    return np.bincount(a[good] * K + b[good], minlength=K*K).reshape(K, K)

def run_blocks(labels):
    """Return valid run-state blocks; -1 breaks a block, never bridges it."""
    labels = np.asarray(labels)
    if not len(labels): return []
    run_states = labels[np.r_[True, labels[1:] != labels[:-1]]]
    blocks = []
    current = []
    for s in run_states:
        if s < 0:
            if current: blocks.append(np.asarray(current, dtype=np.int16))
            current = []
        else:
            current.append(int(s))
    if current: blocks.append(np.asarray(current, dtype=np.int16))
    return blocks

@lru_cache(maxsize=None)
def completion_counts(counts, previous=-1):
    """Return (number of valid orders, total edge counts across those orders).

    Python integers give exact combinatorial counts. Each branch chooses the
    next STATE once, not one of its indistinguishable copies. All state words
    therefore have equal weight. The edge from previous is included.
    """
    if sum(counts) == 0:
        return 1, (0,) * (K*K)
    n_orders = 0
    sums = [0] * (K*K)
    for nxt, available in enumerate(counts):
        if available == 0 or nxt == previous: continue
        rem = list(counts)
        rem[nxt] -= 1
        z, edges = completion_counts(tuple(rem), nxt)
        if z == 0: continue
        n_orders += z
        for j, value in enumerate(edges): sums[j] += value
        if previous >= 0: sums[previous*K + nxt] += z
    return n_orders, tuple(sums)

@lru_cache(maxsize=None)
def expectation_for_counts(counts):
    z, total = completion_counts(tuple(int(x) for x in counts), -1)
    if z <= 0: raise ValueError(f"No valid no-self sequence: {counts}")
    result = np.asarray([x / z for x in total], dtype=float).reshape(K, K)
    if not np.allclose(result.sum(), max(sum(counts)-1, 0), atol=1e-12):
        raise AssertionError("Expected number of transitions is not preserved")
    if not np.allclose(result, result.T, atol=1e-12):
        raise AssertionError("A uniform unrestricted-endpoint null must be reversal symmetric")
    result.setflags(write=False)
    return result

def expected_counts(labels):
    out = np.zeros((K, K), dtype=float)
    for block in run_blocks(labels):
        out += expectation_for_counts(tuple(np.bincount(block, minlength=K)))
    return out

def sample_run_order(counts, rng):
    """Optional exact-weight sequential sampler for the P2.4 handoff.

    Main P2.3 expected counts use the deterministic expectation, not this sampler.
    The sampler returns state words. Reassign each state's original run lengths
    to its sampled positions to create duration-preserving surrogate labels.
    """
    remaining, previous, result = list(counts), -1, []
    while sum(remaining):
        choices, weights = [], []
        for nxt, available in enumerate(remaining):
            if not available or nxt == previous: continue
            rem = remaining.copy()
            rem[nxt] -= 1
            z, _ = completion_counts(tuple(rem), nxt)
            if z: choices.append(nxt); weights.append(z)
        prob = np.asarray(weights, dtype=float)
        prob /= prob.sum()
        nxt = choices[int(rng.choice(len(choices), p=prob))]
        result.append(nxt)
        remaining[nxt] -= 1
        previous = nxt
    return np.asarray(result, dtype=np.int16)

def e_origins(labels):
    """Counts: A,B,C,D -> E, window-initial E, E following unlabeled samples."""
    out = np.zeros(6, dtype=np.int64)
    labels = np.asarray(labels)
    starts = np.flatnonzero(np.r_[True, labels[1:] != labels[:-1]])
    for start in starts:
        if labels[start] != 4: continue
        if start == 0: out[4] += 1
        elif labels[start-1] < 0: out[5] += 1
        else: out[int(labels[start-1])] += 1
    return out

def row_probabilities(counts):
    den = counts.sum(axis=-1, keepdims=True)
    return np.divide(counts, den, out=np.full(np.shape(counts), np.nan, dtype=float), where=den > 0)

def metric_vector(observed, expected):
    """Nine metrics: four primary/secondary C-E measures, net flow, four origins.

    Last two matrix dimensions are from,to. Any leading dimensions are kept.
    """
    observed, expected = np.asarray(observed), np.asarray(expected)
    total = observed.sum(axis=(-2, -1))
    def ratio(a, b):
        return np.divide(a, b, out=np.full(np.broadcast_shapes(np.shape(a), np.shape(b)), np.nan), where=b > 0)
    incoming_e = observed[..., :, 4].sum(axis=-1)
    return np.stack([
        ratio(observed[..., 2, 4]-expected[..., 2, 4], total),
        ratio(observed[..., 4, 2]-expected[..., 4, 2], total),
        ratio(observed[..., 2, 4], observed[..., 2, :].sum(axis=-1)),
        ratio(observed[..., 4, 2], observed[..., 4, :].sum(axis=-1)),
        ratio(observed[..., 2, 4]-observed[..., 4, 2], total),
        *[ratio(observed[..., s, 4], incoming_e) for s in range(4)]
    ], axis=-1)

METRICS = ["excess_share_C_to_E", "excess_share_E_to_C", "prob_C_to_E", "prob_E_to_C",
           "net_C_to_E_share", "origin_A_to_E", "origin_B_to_E", "origin_C_to_E", "origin_D_to_E"]

def t_from_sums(sums, sumsq, n):
    variance_numerator = np.maximum(sumsq - sums*sums/n, 0)
    se = np.sqrt(variance_numerator / (n*(n-1)))
    mean = sums / n
    out = np.divide(mean, se, out=np.zeros_like(mean, dtype=float), where=se > 1e-15)
    nz = (se <= 1e-15) & (np.abs(mean) > 1e-15)
    return np.where(nz, np.where(mean >= 0, np.inf, -np.inf), out)

def signflip_max_t(x, n_perm, rng):
    """Paired subject-vector sign flips and simultaneous max-|t| correction."""
    x = np.asarray(x, dtype=float)
    if not np.isfinite(x).all(): raise ValueError("Use a fixed complete-case sample")
    n, p = x.shape
    sumsq = np.square(x).sum(axis=0)
    obs_t = t_from_sums(x.sum(axis=0), sumsq, n)
    raw_counts, max_counts = np.zeros(p, dtype=int), np.zeros(p, dtype=int)
    max_null = []
    for start in range(0, n_perm, 2500):
        b = min(2500, n_perm-start)
        signs = (rng.integers(0, 2, (b, n), dtype=np.int8)*2-1).astype(float)
        t = np.abs(t_from_sums(signs @ x, sumsq, n))
        maximum = t.max(axis=1)
        raw_counts += np.sum(t >= np.abs(obs_t)-1e-12, axis=0)
        max_counts += np.sum(maximum[:, None] >= np.abs(obs_t)-1e-12, axis=0)
        max_null.append(maximum)
    return obs_t, (raw_counts+1)/(n_perm+1), (max_counts+1)/(n_perm+1), np.concatenate(max_null)

def bootstrap_mean_ci(x, n_boot, rng):
    x = np.asarray(x, dtype=float)
    n = len(x)
    means = []
    for start in range(0, n_boot, 500):
        b = min(500, n_boot-start)
        means.append(x[rng.integers(0, n, (b, n))].mean(axis=1))
    return np.quantile(np.concatenate(means), [0.025, 0.975], axis=0)
