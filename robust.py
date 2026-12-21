"""Worst-case diagnostic allocation under a pooled false-positive bound.

Run 'python robust.py' from the code directory. The cross-check enumerates
channel vertices (only for small cases), retaining both post-probe decisions.
"""
import csv
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import eye, bmat, csr_matrix, vstack

from frontier import laws, validate, lp


def _optimise(objective, rows, bounds):
    result = linprog(-objective, A_ub=rows, b_ub=bounds, method="highs",
                     options={"primal_feasibility_tolerance": 1e-9,
                              "dual_feasibility_tolerance": 1e-9})
    if not result.success:
        raise RuntimeError(result.message)
    return -result.fun, result.x


def robust(p, q, eta, b0, b1, a, upper_c, k):
    """Optimal guaranteed utility and the direct and plus-only policies.

    Known p and q. Each state-0 hit rate is at least a and only the
    state-1 mean of the positive rates is bounded above by upper_c.
    """
    p, q = laws(p, q)
    validate(eta, b0, b1, a, upper_c, k)
    n = len(p)
    eye_n = eye(n, format='csr')
    zeros = np.zeros(n)
    local = bmat([[eye_n, eye_n, None],
                  [None, eye_n, csr_matrix(-np.ones((n, 1)))]], format='csr')
    global_rows = np.array([np.r_[q, k*q, upper_c], np.r_[zeros, p, 0],
                            np.r_[zeros, q, 0], np.r_[zeros, zeros, 1]])
    rows = vstack([local, csr_matrix(global_rows)], format='csr')
    val, x = _optimise(np.r_[p, a*p, 0], rows,
                       np.r_[np.ones(n), zeros, eta, b0, b1, 1])
    return val, x[:n], x[n:2*n]


def _channels(q, upper):
    """Vertices of {0<=c_i<=1, q@c<=upper}, duplicates harmless."""
    n = len(q)
    for bits in product([0., 1.], repeat=n):
        c = np.array(bits)
        slack = upper - q @ c
        if slack >= -1.e-13:
            yield c
            for i in np.flatnonzero((c == 0) & (q > max(0., slack))):
                if slack > 0:
                    vertex = c.copy()
                    vertex[i] = slack/q[i]
                    yield vertex


def adversary_lp(p, q, eta, b0, b1, a, upper_c, k):
    """Independent robust LP for small alphabets with unrestricted policies."""
    p, q = laws(p, q)
    validate(eta, b0, b1, a, upper_c, k)
    n = len(p)
    z = np.zeros(n)
    I = np.eye(n)
    O = np.zeros((n, n))
    rows = list(np.block([[I, I, O, O, z[:, None]],
                          [O, -I, I, O, z[:, None]],
                          [O, -I, O, I, z[:, None]]]))
    rows.extend([np.r_[z, p, z, z, 0], np.r_[z, q, z, z, 0]])
    rhs = list(np.r_[np.ones(n), z, z, b0, b1])
    for c in _channels(q, upper_c):
        rows.append(np.r_[q, k*q, q*c, q*(1-c), 0])
        rhs.append(eta)
    for rates in product([a, 1.], repeat=n):
        rates = np.asarray(rates)
        rows.append(np.r_[-p, z, -p*rates, -p*(1-rates), 1])
        rhs.append(0.)
    return _optimise(np.r_[z, z, z, z, 1], rows, rhs)[0]


def small_budget_slope(p, q, a, upper_c, k):
    """Sharp slope at zero if caps are positive, q_i and upper_c positive."""
    p, q = laws(p, q)
    validate(0, 0, 0, a, upper_c, k)
    if np.any(q <= 0.) or upper_c <= 0.:
        raise ValueError("This slope assumes positive q_i and upper_c")
    idx = np.argsort(-p/q, kind="stable")
    probe = a*np.cumsum(p[idx])/(upper_c+k*np.cumsum(q[idx]))
    return max(np.max(p/q), np.max(probe))


def checks():
    rng = np.random.default_rng(20261222)
    cases = [([1., 0.], [0., 1.], 0., 1., 1., 1., 0., 0.),
             ([.25, .75], [.6, .4], .05, .1, .2, .5, 1., 0.),
             ([.6, .4], [.2, .8], .15, .1, 1., .9, 0., .04),
             ([.45, .55], [.05, .95], .05, 0., 1., .8, .2, .1)]
    for n in range(2, 7):
        for _ in range(20):
            p, q = rng.dirichlet(np.ones(n), 2)
            eta, b0, b1, a, upper, k = rng.random(6)
            cases.append((p, q, eta, b0, b1, a, upper, .25*k))
            eps = .5 * min(q.min(), upper*b0, upper*b1)
            exact = small_budget_slope(p, q, a, upper, .25*k)*eps
            trial = robust(p, q, eps, b0, b1, a, upper, .25*k)[0]
            assert abs(trial-exact) < 1e-8
    errors = []
    for case in cases:
        reduced, d, j = robust(*case)
        unrestricted = adversary_lp(*case)
        errors.append(abs(reduced-unrestricted))
        p, q, eta, b0, b1, a, upper, k = case
        p, q = laws(p, q)
        worst = max(q @ (d+(c+k)*j) for c in _channels(q, upper))
        assert worst <= eta+1e-8 and max(errors) < 1e-8
    print(f"{len(errors)} unrestricted LP checks, maximum absolute error "
          f"{max(errors):.3g}. 100 small-budget slope checks passed.")


def layouts():
    p = np.array([.5, .5])
    q = np.array([1., 2.])/3
    initial = np.array([25., 10.])
    eta, b0, b1, k, a = .05, .5, .4, .02, .98
    with Path(__file__).with_name('robust.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['layout', 'upper_c', 'direct_slope', 'first_probe_slope',
                         'all_probe_slope', 'robust_U0', 'd1', 'd2', 'j1', 'j2',
                         'worst_charge', 'conditional_U0', 'gain_from_conditional'])
        for name, after in [('I', [39., 13.]), ('II', [26., 39.])]:
            c = a-.94*(np.asarray(after)-initial)/(40-initial)
            upper = q @ c
            args = (p, q, eta, b0, b1, a, upper, k)
            value, d, j = robust(*args)
            cert = adversary_lp(*args)
            oracle = lp(p, q, eta, b0, b1, a, c, k)[0]
            worst = max(q @ (d+(v+k)*j) for v in _channels(q, upper))
            assert abs(value-cert) < 1e-9 and abs(worst-eta) < 1e-9
            assert np.allclose(j, eta/(upper+k)) and np.allclose(d, 0.)
            assert abs(value-eta*small_budget_slope(p, q, a, upper, k)) < 1e-9
            row = [upper, max(p/q), a*p[0]/(upper+k*q[0]), a/(upper+k),
                   value, *d, *j, worst, oracle, oracle-value]
            writer.writerow([name, *(f"{v:.12g}" for v in row)])


if __name__ == '__main__':
    checks()
    layouts()
