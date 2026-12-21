"""ROC formula, finite prefix optimiser and independent unrestricted LP."""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import eye, bmat, vstack, csr_matrix


def laws(p, q):
    p, q = map(lambda z: np.asarray(z, dtype=float), (p, q))
    if (p.ndim != 1 or p.shape != q.shape or
            any((z < 0).any() or abs(z.sum() - 1) > 1e-10 or
                not np.all(np.isfinite(z)) for z in [p, q])):
        raise ValueError("Expected a pair of finite probability vectors")
    return p / p.sum(), q / q.sum()


def validate(eta, b0, b1, a, c, k):
    for v in (eta, b0, b1, a, c):
        if not np.all((np.asarray(v) >= 0) & (np.asarray(v) <= 1)):
            raise ValueError("Probabilities must lie in [0,1]")
    if not np.isfinite(k) or k < 0:
        raise ValueError("Invalid trial cost")


def polygon(p, q):
    p, q = laws(p, q)
    active = q > 0
    x, y = q[active], p[active]
    idx = np.argsort(-y/x, kind='stable')
    s = np.r_[0., x[idx].cumsum()]
    r = p[~active].sum() + np.r_[0., y[idx].cumsum()]
    s[-1] = r[-1] = 1.
    return s, r


def solve(p, q, eta, b0, b1, a=1., c=0., k=0.):
    """Return value, Q(direct), Q(trial). Constant test rates a>=c.
    Exact candidate set up to floating point: endpoints, knots and cap switch.
    """
    validate(eta, b0, b1, a, c, k)
    if a < c:
        raise ValueError("Reverse the labels of the trial first")
    s, r = polygon(p, q)
    R = lambda x: np.interp(x, s, r)
    h = c + k
    if h >= a or b0 == 0 or b1 == 0:
        return float(R(eta)), eta, 0.
    top = min(b1, eta/h if h else 1., (1-eta)/(1-h))
    t = np.r_[0., top, (s-eta)/(1-h)]
    if h:
        t = np.r_[t, (eta-s)/h]
    t = np.unique(t[(t >= 0) & (t <= top)])
    gap = R(eta+(1-h)*t) - R(eta-h*t)
    j = np.searchsorted(np.maximum.accumulate(gap), b0, side='right')
    if j < len(t):
        # Linear interpolation of the unique first cap crossing.
        crossing = t[j-1] + (b0-gap[j-1])*(t[j]-t[j-1])/(gap[j]-gap[j-1])
        t = np.r_[t[:j], crossing]
    d = np.maximum(0., eta-h*t)
    u = (1-a)*R(d) + a*R(d+t)
    m = np.argmax(u)
    # Trim any trailing zero-density interval.
    goal = R(d[m]+t[m])
    lo = np.searchsorted(r, goal, side='left')
    end = 0. if lo == 0 else np.interp(goal, r[lo-1:lo+1], s[lo-1:lo+1])
    return float(u[m]), float(d[m]), float(max(0., min(t[m], end-d[m])))


def lp(p, q, eta, b0, b1, a=1., c=0., k=0., pooled=None):
    """General trial rates (vectors allowed). Return U0, J0, J1, U1.
    pooled=(state-1 prevalence, mean cap) replaces both conditional caps.
    """
    p, q = laws(p, q)
    validate(eta, b0, b1, a, c, k)
    n = len(p)
    a, c = np.broadcast_to(a, n), np.broadcast_to(c, n)
    I = eye(n, format='csr')
    A = bmat([[I, I, None, None], [None, -I, I, None],
              [None, -I, None, I]], format='csr')
    z = np.zeros(n)
    u0, u1 = np.r_[p,z,p*a,p*(1-a)], np.r_[q,z,q*c,q*(1-c)]
    j0, j1 = np.r_[z,p,z,z], np.r_[z,q,z,z]
    extra, bound = [u1+k*j1], [eta]
    if pooled is None:
        extra += [j0,j1]
        bound += [b0,b1]
    else:
        pi, total = pooled
        if not 0 <= pi <= 1 or not 0 <= total <= 1:
            raise ValueError("Invalid pooled cap")
        extra += [(1-pi)*j0+pi*j1]
        bound += [total]
    M = vstack([A,csr_matrix(np.array(extra))], format="csr")
    rhs = np.r_[np.ones(n), z, z, bound]
    answer = linprog(-u0, A_ub=M, b_ub=rhs, method="highs",
                     options={'primal_feasibility_tolerance':1e-9,
                              'dual_feasibility_tolerance':1e-9})
    if not answer.success:
        raise RuntimeError(answer.message)
    return tuple(float(row @ answer.x) for row in (u0,j0,j1,u1))


def band_value(R, eta, b0, b1, a, c, k=0.):
    """Batched b0,b1. Ternary search of the concave objective for any ROC."""
    validate(eta, b0, b1, a, c, k)
    if a < c:
        raise ValueError("Reverse trial labels")
    b0, b1 = np.broadcast_arrays(b0, b1)
    h = c+k
    if h >= a:
        return np.full_like(b0, R(eta), dtype=float)
    hi = np.minimum(b1, min(eta/h if h else 1., (1-eta)/(1-h)))
    lo = 0*hi
    def objective(t):
        x = np.maximum(0., eta-h*t)
        r = R(x)
        return r+a*np.minimum(b0, R(np.minimum(1.,x+t))-r)
    if h == 0.:
        return objective(hi)
    best = np.maximum(objective(lo),objective(hi))
    for _ in range(75):
        v, w = (2*lo+hi)/3, (lo+2*hi)/3
        shift = objective(v) < objective(w)
        lo, hi = np.where(shift,v,lo), np.where(shift,hi,w)
    return np.maximum(best,objective((lo+hi)/2))


def audit_radius(n, delta=.05):
    if n < 1 or not 0 < delta < 1:
        raise ValueError("Invalid audit design")
    return np.sqrt(np.log(4/delta)/(2*n))
