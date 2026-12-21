"""Simultaneous score / binary channel audit, synthetic Gaussian populations.

Run python joint_audit.py. Only the small aggregated joint_audit.csv is saved.
The two samples per state are independent. Population laws enter evaluation only.
"""
import csv
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.special import ndtr, betaincinv

SEED, REPS = 20261222, 500
A, C, DELTA = 0.90, 0.10, 0.05
CAPS = np.array([0.05, 0.50, 0.30])
# D and T are upper tails at two thresholds with D contained in T.
GRID = np.r_[np.inf, np.arange(80, -81, -1) / 20, -np.inf]
I, K = np.triu_indices(len(GRID))
DIRECT = I == K


@lru_cache(maxsize=None)
def cp(x, m, tail):
    """Lower and upper one-sided Clopper-Pearson bounds at common tail error."""
    if not (0 <= x <= m and m > 0 and 0 < tail < .5):
        raise ValueError("Invalid binomial count or tail probability")
    lo = 0. if x == 0 else betaincinv(x, m - x + 1, tail)
    hi = 1. if x == m else betaincinv(x + 1, m - x, 1 - tail)
    return lo, hi


def evaluate(p, q, a, c, kappa):
    j0, j1 = p[K] - p[I], q[K] - q[I]
    return np.array([p[I] + a * j0, q[I] + (c+kappa) * j1, j0, j1])


def intervals(tails, radius):
    lo = np.maximum(0., tails - radius)
    hi = np.minimum(1., tails + radius)
    lo[-1], hi[0] = 1., 0.   # finite real scores imply exact endpoint tails
    return lo, hi


def box(tails, radius, rate_lo, rate_hi):
    """Coordinate bounds for D + rate*(T-D) and T-D over ordered CDF intervals."""
    lo, hi = intervals(tails, radius)
    jl = np.maximum(0., lo[K] - hi[I])
    ju = np.where(DIRECT, 0., hi[K] - lo[I])
    # At h>1 the smallest cost uses the largest D up to T, the largest
    # cost uses the smallest D. At identical thresholds the probe set is empty.
    dl = lo[I] if rate_lo <= 1 else np.minimum(hi[I], lo[K])
    du = hi[I] if rate_hi <= 1 else lo[I]
    low = np.where(DIRECT, lo[I], dl + rate_lo*(lo[K] - dl))
    up = np.where(DIRECT, hi[I], du + rate_hi*(hi[K] - du))
    return np.array([low, jl]), np.array([up, ju])


def band(p, q, radius, a, c, kappa):
    lower0, upper0 = box(p, radius, *a)
    lower1, upper1 = box(q, radius, c[0] + kappa, c[1] + kappa)
    def combine(u, v):
        return np.array([u[0], v[0], u[1], v[1]])
    return combine(lower0, lower1), combine(upper0, upper1)


def select(values, use_direct_only=False):
    eligible = np.all(values[1:] <= CAPS[:, None], axis=0)
    if use_direct_only:
        eligible &= DIRECT
    assert np.any(eligible)
    return np.argmax(np.where(eligible, values[0], -np.inf))


def simulate(repeats=REPS):
    s_rng, m_rng = (np.random.default_rng(s) for s in np.random.SeedSequence(SEED).spawn(2))
    channel_tail = (.2*DELTA)/4
    truth = {k: evaluate(ndtr(1-GRID), ndtr(-GRID), A, C, k) for k in (0., .25)}
    groups = {}
    for n in (1000, 10000):
        radius = np.sqrt(np.log(4/(.8*DELTA))/(2*n))
        for _ in range(repeats):
            p, q = (1 - np.searchsorted(np.sort(s_rng.normal(mu, 1., n)), GRID)/n
                    for mu in (1., 0.))
            for m in (100, 1000):
                x, y = m_rng.binomial(m, [A, C])
                a, c = cp(x, m, channel_tail), cp(y, m, channel_tail)
                for kappa in truth:
                    tr = truth[kappa]
                    low, up = band(p, q, radius, a, c, kappa)
                    empirical = evaluate(p, q, x/m, y/m, kappa)
                    optimistic = np.vstack([up[0], low[1:]])
                    pessimistic = np.vstack([low[0], up[1:]])
                    j = select(optimistic)
                    idx = select(pessimistic)
                    direct = select(pessimistic, True)
                    assert low[0,idx] + 1e-12 >= low[0,direct]
                    covered = bool(np.all(tr >= low - 1e-12) and np.all(tr <= up + 1e-12))
                    if covered:
                        assert tr[0,select(tr)] <= up[0,j] + 1e-12
                        assert np.all(tr[1:,idx] <= CAPS + 1e-12)
                    for name, pos in (("plugin", select(empirical)), ("direct", direct), ("joint", idx)):
                        groups.setdefault((n,m,kappa,name), []).append(
                            (tr[0,pos], int(np.any(tr[1:,pos] > CAPS+1e-12)),
                             low[0,pos], up[0,j], int(not covered)))
    return groups


def run():
    assert cp(0, 10, .0025)[0] == 0 and cp(10, 10, .0025)[1] == 1
    # For arbitrary probe charges direct-only policies remain available
    # even with vacuous channel intervals and very few labelled observations.
    p, q = ndtr(1-GRID), ndtr(-GRID)
    lo, up = band(p, q, .04, (0, 1), (0, 1), 2.)
    assert np.all(up[2:,DIRECT] == 0)
    assert np.allclose(up[1,DIRECT], intervals(q, .04)[1])
    output = Path(__file__).with_name("joint_audit.csv")
    with output.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["n_per_state", "m_per_state", "kappa", "policy", "audits",
                         "mean_true_U0", "violations", "mean_policy_lower_U0",
                         "mean_grid_frontier_upper_U0", "simultaneous_band_misses"])
        for key, records in simulate().items():
            data = np.array(records)
            writer.writerow([*key, len(records), f"{data[:,0].mean():.7f}", int(data[:,1].sum()),
                             f"{data[:,2].mean():.7f}", f"{data[:,3].mean():.7f}",
                             int(data[:,4].sum())])


if __name__ == "__main__":
    run()
