"""Finite experiments for governed autonomy. Run with Python 3.10+ and SciPy."""
import csv
from math import log2
import numpy as np
from scipy.optimize import linprog


def experiment(p, q):
    p, q = np.asarray(p, float), np.asarray(q, float)
    if p.ndim != 1 or p.shape != q.shape or any(
        np.any(x < 0) or not np.isclose(x.sum(), 1, atol=1e-10, rtol=0)
        for x in (p, q)
    ):
        raise ValueError("Expected two finite probability vectors")
    return p, q


def roc(p, q, size):
    """Probability of release in state 0 at size measured in state 1."""
    p, q = experiment(p, q)
    if not 0 <= size <= 1:
        raise ValueError("Size outside [0,1]")
    ratio = np.divide(p, q, out=np.full_like(p, np.inf), where=q > 0)
    value = 0.
    for i in np.argsort(-ratio, kind="stable"):
        weight = 1. if q[i] == 0 else min(1., size / q[i])
        value += p[i] * weight
        size = max(0., size - q[i] * weight)
    return value


def frontier(p, q, alpha, b0, b1):
    if not all(0 <= v <= 1 for v in (alpha, b0, b1)):
        raise ValueError("Invalid budget")
    return min(roc(p, q, alpha) + b0, roc(p, q, min(1., alpha + b1)))


def optimise(p, q, alpha, b0, b1, sensitivity=1., false_signal=0.):
    """Independent LP. Variables per block: direct, probe, release after + or -.
    The last two blocks are joint policy weights conditional on each signal
    being supplied, hence both are bounded above by the probe probability.
    """
    p, q = experiment(p, q)
    if not all(0 <= v <= 1 for v in (alpha, b0, b1, sensitivity, false_signal)):
        raise ValueError("Invalid probability")
    n = len(p)
    eye = np.eye(n)
    zero = np.zeros_like(eye)
    z = np.zeros(n)
    def release(law, rate):
        return np.r_[law, z, law * rate, law * (1 - rate)]
    A = np.vstack([np.block([[eye, eye, zero, zero],
                             [zero, -eye, eye, zero],
                             [zero, -eye, zero, eye]]),
                   release(q, false_signal), np.r_[z, p, z, z], np.r_[z, q, z, z]])
    rhs = np.r_[np.ones(n), z, z, alpha, b0, b1]
    result = linprog(-release(p, sensitivity), A_ub=A, b_ub=rhs, method="highs")
    if not result.success:
        raise RuntimeError(result.message)
    return -result.fun


def deficit(entropy, error):
    if not 0 <= error <= .5 or not 0 <= entropy <= 1:
        raise ValueError("Binary model required")
    return max(0., entropy + sum(x * log2(x) for x in (error, 1-error) if x))


if __name__ == "__main__":
    with open("results.csv", "w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["experiment", "alpha", "b0", "b1", "formula", "lp", "noisy_lp", "tv_bound"])
        for name, p, q in [("A", [.6,.4], [.2,.8]), ("B", [.45,.55], [.05,.95])]:
            for b0, b1 in [(0,0), (.1,.1), (.5,.1), (.5,.3), (1,1)]:
                args = p, q, .05, b0, b1
                exact, lp = frontier(*args), optimise(*args)
                assert abs(exact - lp) < 1e-8
                writer.writerow([name, .05, b0, b1] + [round(x, 8) for x in
                    (exact, lp, optimise(*args, .9, .1), min(1., .05 + b1 + .4))])
