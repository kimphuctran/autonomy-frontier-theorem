"""Run numerical cross-checks, print diagnostics and regenerate CSV files."""
import csv
import platform
from time import perf_counter
import numpy as np
import scipy
from scipy.special import ndtr, ndtri
from frontier import solve, lp, band_value, audit_radius, polygon

SENSORS = {'A': ([.6,.4],[.2,.8]), 'B': ([.45,.55],[.05,.95])}


def gaussian(s):
    return ndtr(ndtri(s)+1.)


def cases():
    with open('results.csv','w',newline='') as f:
        out = csv.writer(f)
        out.writerow(['b0','b1','perfect_A','perfect_B','noisy_A','noisy_B'])
        for b0,b1 in [(0,0),(.1,.1),(.5,.1),(.5,.2),(.5,.3),(.5,.4),(1,1)]:
            row = []
            for a,c in [(1,0),(.9,.1)]:
                for p,q in SENSORS.values():
                    args = p,q,.05,b0,b1,a,c
                    val = solve(*args)[0]
                    assert abs(val-lp(*args)[0]) < 1e-9
                    row.append(round(val,10))
            out.writerow([b0,b1]+row)
    for t in (19/128,19/72):
        vals = [solve(p,q,.05,.5,t,.9,.1)[0] for p,q in SENSORS.values()]
        assert abs(vals[0]-vals[1])<1e-10
    for t in np.linspace(0,1,1001):
        ua,ub = [solve(p,q,.05,.5,t,.9,.1)[0] for p,q in SENSORS.values()]
        assert abs(ua-(.15+2.4*min(t,1/6))) < 1e-9
        assert abs(ub-(.45+36/95*min(t,19/54))) < 1e-9
    for p,q in [([1,0],[0,1]),([1],[1]),([.4,.6,0],[0,.8,.2])]:
        for e in [0,.5,1]:
            for a,c,k in [(1,0,0),(.4,.1,.2),(.8,.6,.35),(.7,.7,0)]:
                args = p,q,e,.2,.4,a,c,k
                assert abs(solve(*args)[0]-lp(*args)[0]) < 1e-9
    print('Pooled comparator: name, U0, J0, J1, U1')
    for name,(p,q) in SENSORS.items():
        print(name,lp(p,q,.05,.5,.1,.9,.1,pooled=(.05,.48)))
    with open('gaussian.csv','w',newline='') as f:
        out = csv.writer(f)
        out.writerow(['eta','direct','perfect','noisy','asymmetric','coupled'])
        for e in [.01,.05,.10,.20]:
            row = [e,gaussian(e)]
            for a,c,k in [(1,0,0),(.9,.1,0),(.65,.2,0),(.9,.1,.25)]:
                row.append(float(band_value(gaussian,e,.5,.3,a,c,k)))
            out.writerow(row)
    print('Audit radii at n=1000,10000:',*[audit_radius(n) for n in (1000,10000)])
    for n in (1000,10000):
        r = audit_radius(n)
        print('Tightened Gaussian illustration', n,
              band_value(gaussian,.05-r,.5-2*r,.3-2*r,.9,.1))


def comparisons():
    rng = np.random.default_rng(1931)
    worst = np.zeros(3)
    with open('comparison.csv','w',newline='') as f:
        out = csv.writer(f)
        out.writerow(['n','case','a','c','k','eta','b0','b1','formula','lp','error'])
        for n in (2,3,5,10,25,50):
            for rep in range(50):
                p,q = rng.dirichlet(np.ones(n),2)
                eta,b0,b1 = rng.random(3)
                c,a = np.sort(rng.random(2))
                k = rng.random()
                for case,(u,v,w) in enumerate([(1.,0.,0.),(a,c,0.),(a,c,k)]):
                    args = p,q,eta,b0,b1,u,v,w
                    val,d,t = solve(*args)
                    full = lp(*args)[0]
                    err = abs(val-full)
                    s,r = polygon(p,q)
                    direct, all_exposed = np.interp([d,d+t],s,r)
                    assert max(d+(v+w)*t-eta,t-b1,all_exposed-direct-b0) < 1e-8
                    assert abs((1-u)*direct+u*all_exposed-val)<1e-8
                    worst[case] = max(worst[case],err)
                    out.writerow([n,case,u,v,w,eta,b0,b1,val,full,err])
    print("Maximum absolute errors",worst)
    assert max(worst)<1e-8


def benchmark():
    rng = np.random.default_rng(2026)
    with open('timing.csv','w',newline='') as f:
        out = csv.writer(f)
        out.writerow(['atoms','formula_ms','lp_ms'])
        for n in (10,100,1000):
            elapsed = []
            for rep in range(11):
                p,q = rng.dirichlet(np.ones(n),2)
                args = p,q,.05,.5,.3,.9,.1
                t0 = perf_counter()
                val = solve(*args)[0]
                t1 = perf_counter()
                ref = lp(*args)[0]
                t2 = perf_counter()
                assert abs(val-ref)<1e-8
                if rep:
                    elapsed.append([t1-t0,t2-t1])
            out.writerow([n,*(np.median(elapsed,axis=0)*1e3)])


if __name__ == '__main__':
    print(platform.python_version(),np.__version__,scipy.__version__,platform.machine())
    cases()
    comparisons()
    benchmark()
