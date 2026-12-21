"""Population comparisons for known binary channels and strictly positive atoms.

The fixed rankings compare policies, not fitted predictors. Price centres the
ranking at the direct-only ROC slope. The one-edge oracle tests all contiguous
bands with at most one partially probed atom, including the no-probe case.
"""
import csv
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from frontier import solve, lp
from verify import SENSORS


SETTINGS = [(.05,.9,.1),(.5,.9,.1),(.05,.65,.2),(.5,.65,.2)]
COLUMNS = ['prevalence','a','c','direct','uncertainty','value','information',
           'price','one_edge','exact','gap','strict_fraction','price_gap',
           'price_strict_fraction','edge_gap','edge_strict_fraction']


def rankings(p,q,a,c,pi):
    """Uncertainty, expected correct-class probability gain and information."""
    r=(1-pi)*p/((1-pi)*p+pi*q)
    before=r*r+(1-r)**2
    after=np.zeros_like(r)
    for u,v in [(a,c),(1-a,1-c)]:
        prob=r*u+(1-r)*v
        after+=((r*u)**2+((1-r)*v)**2)/prob
    def entropy(x):
        return -x*np.log2(x)-(1-x)*np.log2(1-x)
    information=entropy(r*a+(1-r)*c)-r*entropy(a)-(1-r)*entropy(c)
    return 1-before,after-before,information


def price_score(p,q,eta,a,c,k):
    """Incremental Lagrangian reward at the no-probe shadow price.

    Divide by p+price*q to put all atoms on the same conditional scale.
    This score is monotone on either side of the price, so its prefixes are
    contiguous in likelihood-ratio order. No full-frontier fit is used.
    """
    r=p/q
    order=np.argsort(-r)
    cut=np.searchsorted(q[order].cumsum(),eta,side='left')
    price=r[order[min(cut,len(r)-1)]]
    return (a*r-(c+k)*price-np.maximum(0.,r-price))/(r+price)


def prefixes(score):
    """Yield the fully probed indices and one optional fractional index."""
    assert len(np.unique(score))==len(score)
    order=np.argsort(-score)
    for i,edge in enumerate(order):
        yield order[:i], edge


def bands(p,q):
    """All full cores and one fractional left or right endpoint in LR order."""
    order=np.argsort(-p/q)
    for i,edge in enumerate(order):
        yield order[:0], edge
        for first in range(i):
            yield order[first:i], edge
        for end in range(i+2,len(p)+1):
            yield order[i+1:end], edge


def best_lp(p,q,choices,eta,b0,b1,a,c,k):
    """Enumerate possible edges. Direct decisions elsewhere remain unrestricted."""
    n=len(p)
    mat=np.vstack([np.c_[np.eye(n),np.eye(n)],
                   np.r_[q,(c+k)*q],np.r_[np.zeros(n),p],np.r_[np.zeros(n),q]])
    rhs=np.r_[np.ones(n),eta,b0,b1]
    best=0.
    for core,edge in choices:
        p0=p[core].sum()
        q0=q[core].sum()
        if p0>b0+1.e-12 or q0>b1+1.e-12 or (c+k)*q0>eta+1.e-12:
            continue
        bounds=[(0,1)]*n+[(0,0)]*n
        for i in core:
            bounds[n+i]=(1,1)
        bounds[n+edge]=(0,1)
        res=linprog(-np.r_[p,a*p],A_ub=mat,b_ub=rhs,bounds=bounds,method='highs',
                    options={'primal_feasibility_tolerance':1e-9,
                             'dual_feasibility_tolerance':1e-9})
        if not res.success:
            raise RuntimeError(res.message)
        assert np.max(mat@res.x-rhs)<1e-8
        best=max(best,-res.fun)
    return best


def nested_value(p,q,eta,b0,b1,a,c,k):
    """Independently recover the two-edge policy from the scalar solution."""
    val,x,t=solve(p,q,eta,b0,b1,a,c,k)
    order=np.argsort(-p/q)
    ps,qs=p[order],q[order]
    start=np.r_[0.,qs.cumsum()[:-1]]
    d=np.clip((x-start)/qs,0.,1.)
    j=np.clip((x+t-start)/qs,0.,1.)-d
    assert np.min(j)>-1e-9 and np.max(d+j)<1+1e-9
    assert max(qs@(d+(c+k)*j)-eta, ps@j-b0, qs@j-b1)<1e-8
    assert abs(ps@(d+a*j)-val)<1e-8
    assert np.sum((j>1e-9)&(j<1-1e-9))<=2
    return val


def main():
    rng=np.random.default_rng(2604)
    rows=[]
    for rep in range(200):
        p,q=rng.dirichlet(np.ones(6),2)
        for pi,a,c in SETTINGS:
            eta,b0,b1,k=.05,.50,.30,.02
            pars=eta,b0,b1,a,c,k
            exact=nested_value(p,q,*pars)
            direct=solve(p,q,eta,0,0)[0]
            oracle=lp(p,q,*pars)[0]
            assert abs(exact-oracle)<1e-8
            unc,dv,ig=rankings(p,q,a,c,pi)
            price=price_score(p,q,eta,a,c,k)
            vu,vd,vg,vp=[best_lp(p,q,prefixes(s),*pars) for s in [unc,dv,ig,price]]
            ve=best_lp(p,q,bands(p,q),*pars)
            assert min(vu,vd,vg,vp)>=direct-1e-8
            assert max(vu,vd,vg,vp)<=ve+1e-8 and ve<=exact+1e-8
            rows.append([rep,pi,a,c,direct,vu,vd,vg,vp,ve,exact,
                         exact-vd,int(exact-vd>1e-8),exact-vp,int(exact-vp>1e-8),
                         exact-ve,int(exact-ve>1e-8)])
    with open('ranking.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['rep']+[x.replace('strict_fraction','strict') for x in COLUMNS])
        out.writerows(rows)
    with open('comparison_summary.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(COLUMNS)
        for pi,a,c in SETTINGS:
            selected=np.array([row[4:] for row in rows if row[1:4]==[pi,a,c]])
            out.writerow([pi,a,c,*selected.mean(axis=0)])
    for name,(p,q) in SENSORS.items():
        print('coupled only vs conditional caps',name,
              lp(p,q,.05,1,1,.9,.1,.02),lp(p,q,.05,.5,.3,.9,.1,.02))
    for c in (.6248888888888888,.35333333333333333):
        print('geometry-blind',lp([1],[1],.05,.5,.4,.98,c,.02))
    print('All 800 population comparisons passed. Strict gaps exceed 1e-8.')
    print(Path('comparison_summary.csv').read_text().strip())


def plot():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with open('comparison_summary.csv') as src:
        data=list(csv.DictReader(src))
    plt.rcParams.update({'pdf.fonttype':42,'font.size':10,'axes.spines.right':False,
                         'axes.spines.top':False, 'text.color':'#19354a'})
    fig,ax=plt.subplots(figsize=(8,3.55),layout='constrained')
    styles=[('value','Value ranking','#ae4820'),('price','Price ranking','#6285a2'),
            ('one_edge','One edge','#343459'),('exact','Exact optimum','#006960')]
    for j,(key,label,colour) in enumerate(styles):
        heights=np.array([float(row[key]) for row in data])
        columns=ax.bar(np.arange(4)+(j-1.5)*.215,heights,.198,color=colour,label=label)
        ax.bar_label(columns,fmt='%.3f',fontsize=7.5,padding=2)
    ax.axhline(float(data[0]['direct']),ls=':',color='#374352',lw=1.1)
    ax.set_xticks(np.arange(4),['0.90 / 0.10\n5% conflict','0.90 / 0.10\n50% conflict','0.65 / 0.20\n5% conflict','0.65 / 0.20\n50% conflict'])
    ax.grid(axis='y',alpha=.2)
    ax.set_axisbelow(True)
    ax.set_ylim(0,.68)
    ax.set_xlim(-.5,3.5)
    ax.set_ylabel('Mean useful commitment')
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1.0),frameon=False,ncol=4,fontsize=9)
    Path('figures').mkdir(exist_ok=True)
    fig.savefig('figures/comparison.png',dpi=200,facecolor='white',bbox_inches='tight',pad_inches=.15)
    fig.savefig('../comparison.pdf',bbox_inches='tight',pad_inches=.04)
    plt.close(fig)


if __name__=='__main__':
    main()
    plot()
