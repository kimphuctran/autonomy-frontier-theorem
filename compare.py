"""Population comparisons. See README for the distinction between rules and trained systems."""
import csv
import numpy as np
from scipy.optimize import linprog
from frontier import solve, lp
from verify import SENSORS


def rankings(p,q,a,c,pi):
    """Uncertainty and expected correct-class probability gain (Pona et al., Eq. 6)."""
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


def ranked(p,q,score,eta,b0,b1,a,c,k):
    """Best common-budget policy for a probe ranking, with one fractional boundary.
    Complete-score ties need further splitting. The instances have distinct scores.
    """
    assert len(np.unique(score))==len(p)
    order=np.argsort(-score)
    p,q=p[order],q[order]
    n=len(p)
    mat=np.vstack([np.c_[np.eye(n),np.eye(n)],
                   np.r_[q,(c+k)*q],np.r_[np.zeros(n),p],np.r_[np.zeros(n),q]])
    rhs=np.r_[np.ones(n),eta,b0,b1]
    best=0.
    for i in range(n):
        bounds=[(0,1)]*n+[(1,1)]*i+[(0,1)]+[(0,0)]*(n-i-1)
        res=linprog(-np.r_[p,a*p],A_ub=mat,b_ub=rhs,bounds=bounds,method='highs')
        if res.status==2:
            break
        if not res.success:
            raise RuntimeError(res.message)
        assert np.max(mat@res.x-rhs)<1e-8
        best=max(best,-res.fun)
    return best


def main():
    rng=np.random.default_rng(2604)
    rows=[]
    for rep in range(200):
        p,q=rng.dirichlet(np.ones(6),2)
        for pi,a,c in [(.05,.9,.1),(.5,.9,.1),(.05,.65,.2),(.5,.65,.2)]:
            eta,b0,b1,k=.05,.50,.30,.02
            pars=eta,b0,b1,a,c,k
            exact=solve(p,q,*pars)[0]
            direct=solve(p,q,eta,0,0)[0]
            oracle=lp(p,q,*pars)[0]
            assert abs(exact-oracle)<1e-8
            unc,dv,ig=rankings(p,q,a,c,pi)
            vu,vd,vg=[ranked(p,q,s,*pars) for s in [unc,dv,ig]]
            assert min(vu,vd,vg)>=direct-1e-8 and max(vu,vd,vg)<=exact+1e-8
            rows.append([rep,pi,a,c,direct,vu,vd,vg,exact,exact-vd,int(exact-vd>1e-8)])
    with open('ranking.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['rep','prevalence','a','c','direct','uncertainty','value','information','exact','gap','strict'])
        out.writerows(rows)
    with open('comparison_summary.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['prevalence','a','c','direct','uncertainty','value','information','exact','gap','strict_fraction'])
        for pi,a,c in [(.05,.9,.1),(.5,.9,.1),(.05,.65,.2),(.5,.65,.2)]:
            selected=np.array([row[4:] for row in rows if row[1:4]==[pi,a,c]])
            out.writerow([pi,a,c,*selected.mean(axis=0)])
    for name,(p,q) in SENSORS.items():
        print('coupled only vs conditional caps',name,
              lp(p,q,.05,1,1,.9,.1,.02),lp(p,q,.05,.5,.3,.9,.1,.02))
    for c in (.6248888888888888,.35333333333333333):
        print('geometry-blind',lp([1],[1],.05,.5,.4,.98,c,.02))




def plot():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from pathlib import Path
    with open('comparison_summary.csv') as src:
        data=np.asarray(list(csv.reader(src))[1:],float)
    plt.rcParams.update({'pdf.fonttype':42,'font.size':10,'axes.spines.right':False,
                         'axes.spines.top':False, 'text.color':'#19354a'})
    fig,ax=plt.subplots(figsize=(8,3.55),layout='constrained')
    styles=[('Direct only','#8492a1'),('Value ranking','#ae4820'),('Exact optimum','#006960')]
    for j,(label,colour) in enumerate(styles):
        heights=data[:,[3,5,7][j]]
        columns=ax.bar(np.arange(4)+(j-1)*.25,heights,.23,color=colour,label=label)
        ax.bar_label(columns,fmt='%.3f',fontsize=8,padding=2)
    ax.set_xticks(np.arange(4),['0.90 / 0.10\n5% conflict','0.90 / 0.10\n50% conflict','0.65 / 0.20\n5% conflict','0.65 / 0.20\n50% conflict'])
    ax.grid(axis='y',alpha=.2)
    ax.set_axisbelow(True)
    ax.set_ylim(0,.71)
    ax.set_ylabel('Mean useful commitment')
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1.0),frameon=False,ncol=3)
    Path('figures').mkdir(exist_ok=True)
    fig.savefig('figures/comparison.png',dpi=200,facecolor='white',bbox_inches='tight',pad_inches=.15)
    fig.savefig('../comparison.pdf',bbox_inches='tight',pad_inches=.04)
    plt.close(fig)

if __name__=='__main__':
    main()
    plot()
