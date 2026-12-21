"""Generate vector illustrations in the parent directory for LaTeX."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FormatStrFormatter
import numpy as np
from frontier import band_value

plt.rcParams.update({'font.size':10,'axes.spines.right':False,'axes.spines.top':False,
                     'axes.labelcolor':'#233849','text.color':'#172f44','axes.edgecolor':'#677785',
                     'font.family':'DejaVu Sans','axes.titlesize':11,'pdf.fonttype':42,
                     'axes.titlelocation':'left','axes.titlepad':9,'lines.linewidth':2.1})
A='#006960'
B='#963b1b'
D='#203c65'
def ra(s):
    return np.minimum(3*s,.5+.5*s)
def rb(s):
    return np.minimum(9*s,(8+11*s)/19)

def axes(ax,x,y):
    ax.grid(color='#dfe6ea',linewidth=.6)
    ax.set_axisbelow(True)
    ax.set_xlabel(x)
    ax.set_ylabel(y)

def export(fig,name):
    fig.savefig('../'+name+'.pdf',bbox_inches='tight',pad_inches=.05)
    from pathlib import Path
    Path('figures').mkdir(exist_ok=True)
    fig.savefig('figures/'+name+'.png',dpi=200,bbox_inches='tight',pad_inches=.16,facecolor='white')
    plt.close(fig)

def first():
    fig,ax=plt.subplots(1,2,figsize=(8,3.15),layout='constrained')
    s=np.linspace(0,1,1001)
    left,right=ax
    left.set_title('(a)  Initial experiments')
    axes(left,'False release allowance  $s$','Optimal useful release')
    left.plot(s,ra(s),color=A,label='A')
    left.plot(s,rb(s),'--',color=B,label='B')
    left.scatter(4/23,12/23,color=D,s=22,zorder=4)
    left.annotate('$s=4/23$',(4/23,12/23),(.39,.28),arrowprops={'arrowstyle':'->','color':D})
    left.legend(frameon=False,loc='lower right')
    left.set(xlim=(0,1),ylim=(0,1.02))
    right.set_title('(b)  A with a perfect trial')
    axes(right,'Cumulative mass under $Q$','Cumulative mass under $P$')
    for l,r,col,label in [(0,.05,D,'Direct'),(.05,.2,A,'Trial'),(.2,.35,'#687686','Hold')]:
        right.axvspan(l,r,facecolor=col,alpha=.09)
        x=np.linspace(l,r,100)
        right.plot(x,ra(x),color=col,lw=3)
        right.text((l+r)/2,.76,label,ha='center',color=col,fontsize=9)
    right.scatter([.05,.2],[.15,.6],color=D,zorder=5,s=18)
    for x in [.05,.2]:
        right.vlines(x,0,ra(x),color=D,ls=':',lw=1)
    right.set(xlim=(0,.35),ylim=(0,.84),xticks=[0,.05,.1,.2,.3,.35])
    export(fig,'prefix')

def crossings():
    fig,ax=plt.subplots(1,2,figsize=(8,3.23),layout='constrained',sharey=True)
    for axis,(a,c,l,r,title) in zip(ax,[(1,0,4/23-.05,19/55,'(a)  Perfect trial'),(.9,.1,19/128,19/72,'(b)  Noisy trial')]):
        x=np.linspace(0,.45,901)
        axis.set_title(title)
        axes(axis,'Trial cap in state 1,  $b_1$','Useful release' if axis==ax[0] else '')
        y=band_value(ra,.05,.5,x,a,c)
        z=band_value(rb,.05,.5,x,a,c)
        axis.axvspan(l,r,color=A,alpha=.09)
        axis.plot(x,y,color=A,label='A')
        axis.plot(x,z,'--',color=B,label='B')
        for t in (l,r):
            axis.axvline(t,ls=':',color=D,lw=.9)
            axis.scatter(t,band_value(ra,.05,.5,t,a,c),s=16,color=D,zorder=4)
            axis.text(t,.22,f'{t:.3f}',fontsize=9,ha='center',bbox=dict(facecolor='white',edgecolor='none',pad=1))
        axis.set(xlim=(0,.45),ylim=(.12,.76),xticks=np.arange(0,.41,.1))
        axis.legend(frameon=False,loc='lower right',ncol=2,handlelength=1.5,columnspacing=.8,borderpad=0)
    export(fig,'crossings')

def maps():
    fig,axs=plt.subplots(1,3,figsize=(8.25,3.22),layout='constrained',sharey=True)
    cm=LinearSegmentedColormap.from_list('diff',[B,'#fffdfa',A])
    g=np.linspace(0,1,251)
    b1,b0=np.meshgrid(g,g)
    for i,(ax,(a,c,e,title)) in enumerate(zip(axs,[(1,0,.05,'Perfect,  $\\eta=0.05$'),(.9,.1,.05,'Noisy,  $\\eta=0.05$'),(.9,.1,.10,'Noisy,  $\\eta=0.10$')])):
        val=band_value(ra,e,b0,b1,a,c)-band_value(rb,e,b0,b1,a,c)
        val[np.abs(val)<1e-10]=0
        pic=ax.imshow(val,origin='lower',extent=(0,1,0,1),vmin=-.12,vmax=.12,cmap=cm,interpolation='nearest')
        ax.contour(g,g,val,levels=[1e-7],colors=[D],linewidths=.8)
        ax.axhline(.5,ls='--',color='#303245',lw=.8)
        ax.set_title(title,fontsize=10)
        ax.set_xticks([0,.25,.5,.75,1],['0','.25','.50','.75','1'])
        ax.tick_params(labelsize=8)
        ax.set_xlabel('$b_1$',labelpad=1)
        if i==0: ax.set_ylabel('$b_0$')
    cb=fig.colorbar(pic,ax=axs,location='bottom',shrink=.82,aspect=45,pad=.03,extend='both')
    cb.set_label('Useful release difference   $V_A-V_B$     (brown favours B, teal favours A)',fontsize=9)
    cb.set_ticks([-.12,-.06,0,.06,.12])
    cb.ax.tick_params(labelsize=8)
    export(fig,'regions')

if __name__=='__main__':
    first()
    crossings()
    maps()
