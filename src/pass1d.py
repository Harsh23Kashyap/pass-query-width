"""One-dimensional PASS reimplementation (arXiv 2103.15994v1, Sections 3 and 4) with US and ST baselines.

Queries are rank intervals [lo, hi) over rows sorted by the predicate column, so a predicate
x <= C <= y on pickup time maps to a contiguous rank range. Only SUM is implemented.
"""
import numpy as np
import pyarrow.parquet as pq

DATA = "../../cache/datasets/nyc-tlc-yellow-2019-01/yellow_tripdata_2019-01.parquet"
DATA_SHA256 = "3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d"


def load_sorted(path=DATA):
    t = pq.read_table(path, columns=["tpep_pickup_datetime", "trip_distance"])
    ts = t.column("tpep_pickup_datetime").to_numpy().astype("int64")
    a = t.column("trip_distance").to_numpy().astype("float64")
    order = np.argsort(ts, kind="stable")
    return a[order]


def random_queries(n_rows, n_queries, rng, width=None):
    """width=None: both endpoints uniform over ranks (our reading of 'random queries').
    width=(w_lo, w_hi): width uniform in rows over that range, start uniform."""
    if width is None:
        e = rng.integers(0, n_rows + 1, size=(n_queries, 2))
        lo, hi = e.min(1), e.max(1)
        bad = hi - lo < 2
        hi[bad] = np.minimum(lo[bad] + 2, n_rows)
        lo[bad] = hi[bad] - 2
    else:
        w = rng.integers(width[0], width[1] + 1, size=n_queries)
        lo = rng.integers(0, n_rows - w + 1)
        hi = lo + w
    return np.stack([lo, hi], 1)


def true_sums(a, q):
    c = np.concatenate([[0.0], np.cumsum(a)])
    return c[q[:, 1]] - c[q[:, 0]]


def _sample_sum(sample_pos, sample_val, scale, lo, hi):
    """Scaled sum of sampled values with rank in [lo, hi); sample_pos sorted."""
    c = np.concatenate([[0.0], np.cumsum(sample_val)])
    i = np.searchsorted(sample_pos, lo, "left")
    j = np.searchsorted(sample_pos, hi, "left")
    return scale * (c[j] - c[i])


def uniform_estimates(a, q, rate, rng):
    n = len(a)
    k = int(round(rate * n))
    pos = np.sort(rng.choice(n, size=k, replace=False))
    return _sample_sum(pos, a[pos], n / k, q[:, 0], q[:, 1])


def stratified(a, bounds, rate, rng):
    """Proportional stratified sample over the strata given by bounds (length B+1, rank cut points)."""
    n = len(a)
    k_total = int(round(rate * n))
    strata = []
    for s, e in zip(bounds[:-1], bounds[1:]):
        size = e - s
        k = max(2, int(round(k_total * size / n)))
        k = min(k, size)
        pos = np.sort(rng.choice(size, size=k, replace=False)) + s
        strata.append((s, e, pos, a[pos], size / k))
    return strata


def strata_estimates(strata, q):
    est = np.zeros(len(q))
    for s, e, pos, val, scale in strata:
        lo = np.clip(q[:, 0], s, e)
        hi = np.clip(q[:, 1], s, e)
        est += _sample_sum(pos, val, scale, lo, hi)
    return est


def pass_estimates(a, bounds, strata, q):
    """Exact sums for leaves fully inside the query; sample estimates for partly covered leaves."""
    c = np.concatenate([[0.0], np.cumsum(a)])
    est = np.zeros(len(q))
    exact = np.zeros(len(q))
    for s, e, pos, val, scale in strata:
        lo = np.clip(q[:, 0], s, e)
        hi = np.clip(q[:, 1], s, e)
        full = (lo == s) & (hi == e)
        part = (hi > lo) & ~full
        exact_part = np.where(full, c[e] - c[s], 0.0)
        est += exact_part + np.where(part, _sample_sum(pos, val, scale, lo, hi), 0.0)
        exact += exact_part
    return est, exact


def equal_depth_bounds(n, b):
    return np.linspace(0, n, b + 1).round().astype(int)


def _leaf_cost(v):
    """Max over prefix and suffix sub-queries of (leaf size) * var(phi), phi = value times in-query indicator.
    With proportional allocation the estimator variance of a partial leaf is proportional to this."""
    m = len(v)
    if m < 2:
        return 0.0
    tot1, tot2 = v.sum(), (v * v).sum()
    p1 = np.cumsum(v)[:-1]
    p2 = np.cumsum(v * v)[:-1]
    best = 0.0
    for s1, s2 in ((p1, p2), (tot1 - p1, tot2 - p2)):
        var = s2 / m - (s1 / m) ** 2
        best = max(best, float(var.max()))
    return m * best


def _greedy_count(v, thr, k_max):
    """Leaves needed when each leaf grows as far as its cost stays under thr (cost grows with length)."""
    cuts = [0]
    i, m = 0, len(v)
    while i < m:
        lo, hi = i + 1, m
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if _leaf_cost(v[i:mid]) <= thr:
                lo = mid
            else:
                hi = mid - 1
        i = max(lo, i + 1)
        cuts.append(i)
        if len(cuts) - 1 > k_max:
            return None
    return cuts


def adp_bounds(a, k, m, rng, iters=40):
    """Approximate min-max partitioning: bisection on the max leaf cost, greedy leaf growth, on a uniform sample of m rows."""
    n = len(a)
    pos = np.sort(rng.choice(n, size=m, replace=False))
    v = a[pos]
    lo_t, hi_t = 0.0, _leaf_cost(v)
    best = None
    for _ in range(iters):
        mid = (lo_t + hi_t) / 2
        cuts = _greedy_count(v, mid, k)
        if cuts is None:
            lo_t = mid
        else:
            hi_t, best = mid, cuts
    if best is None:
        best = _greedy_count(v, hi_t, k)
    rank_cuts = [0] + [int(pos[c]) for c in best[1:-1]] + [n]
    return np.array(sorted(set(rank_cuts)))


def rel_err(est, truth):
    return np.abs(est - truth) / np.abs(truth)
