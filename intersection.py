"""Static sight lines and the selection effect at an occluded intersection."""
import csv
from math import isclose
import numpy as np
from frontier import solve, lp


def corner(l0, l1, d0=6., d1=5.):
    z=(l1-l0)/(l1/d1-l0/d0)
    w=l0*(1-z/d0)
    assert 0<z<d1 and w>0
    assert isclose(w*d1/(d1-z),l1)
    return w,z


def evaluate():
    initial=np.array([25.,10.])
    q=(40-initial)/(40-initial).sum()
    p=np.array([.5,.5])
    eta,b0,b1,k=.05,.50,.40,.02
    with open('intersection.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['layout','c1','c2','c_mean','pooled_U0','pooled_true_cost',
                      'conditional_U0','conditional_J0','conditional_J1','conditional_U1'])
        for name,after in [('I',[39.,13.]),('II',[26.,39.])]:
            for v,w in zip(initial,after):
                print(name,v,w,'corner',corner(v,w))
            c=.98-.94*(np.array(after)-initial)/(40-initial)
            avg=q@c
            val,d,t=solve(p,q,eta,b0,b1,.98,avg,k)
            assert abs(d)<1e-10 and d+t<=q[0]
            actual=d+(c[0]+k)*t
            conditional=lp(p,q,eta,b0,b1,.98,c,k)
            assert conditional[3]+k*conditional[2]<=eta+1e-9
            assert np.isclose(conditional[0],.4968333333333333 if name=='I' else .3142)
            assert (actual>eta)==(name=='II')
            out.writerow([name,*c,avg,val,actual,*conditional])


def draw():
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib.patches import Rectangle, FancyBboxPatch
    import matplotlib.pyplot as plt
    plt.rcParams.update({'pdf.fonttype':42, 'font.size':10})
    w,z=corner(10,39)
    fig,ax=plt.subplots(figsize=(8,2.95))
    ax.set_xlim(-44,5)
    ax.set_ylim(-9,2.2)
    ax.add_patch(Rectangle((-44,-.8),49,1.6,color='#e7edf1'))
    ax.add_patch(Rectangle((-1.4,-9),2.8,8.2,color='#e7edf1'))
    ax.plot([-44,4],[0,0],'--',color='#8a9ba8',lw=1)
    ax.add_patch(Rectangle((-44,-9),44-w,9-z,color='#c4ccd4'))
    ax.text(-29,-7.2,'Building blocks the view',color='#25374c',ha='center',fontsize=11)
    ax.plot([-39,0],[0,-5],color='#006960',lw=1.8)
    ax.plot([-10,0],[0,-6],color='#963b1b',lw=1.8)
    ax.plot([-39,-10],[0,0],color='#006960',lw=3)
    ax.scatter([-39,-10,0,0,-w],[0,0,-5,-6,-z],s=[30,30,30,30,16],c=['#006960','#963b1b','#006960','#963b1b','#182c40'],zorder=4)
    ax.text(-39,1.2,'39 m',ha='center',color='#006960')
    ax.text(-10,1.2,'10 m',ha='center',color='#963b1b')
    ax.text(-24.5,1.2,'Newly visible segment',ha='center',color='#006960')
    ax.text(.85,-4.95,'Probe',va='center',color='#006960')
    ax.text(.85,-6.15,'Stop',va='center',color='#963b1b')
    ax.text(.8,1.2,'Conflict point',ha='center',color='#223448')
    ax.scatter(0,0,s=60,color='#223448',marker='x',lw=2)
    ax.annotate('Cross traffic',(-26,-2.55),(-38,-2.55),va='center',color='#29445c',arrowprops=dict(arrowstyle='->',color='#29445c'))
    ax.annotate('Corner',(-w,-z),(-11,-6.9),va='center',color='#23364c',arrowprops=dict(arrowstyle='->',color='#23364c'))
    ax.axis('off')
    fig.savefig('../sight.pdf',bbox_inches='tight',pad_inches=.05)
    from pathlib import Path
    Path('figures').mkdir(exist_ok=True)
    fig.savefig('figures/sight.png',dpi=200,bbox_inches='tight',pad_inches=.16,facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    evaluate()
    draw()
