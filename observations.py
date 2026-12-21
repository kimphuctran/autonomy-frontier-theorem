"""Compare the cost of the same decision rule under intact and broken pairs."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

def draw():
    plt.rcParams.update({'pdf.fonttype':42, 'font.size':10, 'text.color':'#19354a',
                         'axes.spines.top':False, 'axes.spines.right':False,
                         'axes.spines.left':False, 'axes.edgecolor':'#8698a6'})
    fig,axes=plt.subplots(1,2,figsize=(8.4,3.8),layout='constrained',sharey=True)
    colors=['#006960','#994527']
    for ax,fn,title in zip(axes,['paired.csv','digits.csv'],
                          ['a   Chemical measurements','b   Handwritten digits']):
        with open(fn) as f:
            data=list(csv.DictReader(f))
        ax.set_title(title,loc='left',size=11,color='#19354a',pad=10)
        ax.tick_params(axis='y',length=0,labelsize=9)
        for i,row in enumerate(data):
            y=6-i-(i>=3)*.65
            x=float(row['held_cost'])
            xp=float(row['held_product_cost'])
            ax.plot([x,xp],[y,y],color='#9aadb8',lw=2,zorder=1)
            lo,hi=map(float,[row['min_cost'],row['max_cost']])
            ax.plot([lo,hi],[y,y],lw=1,color=colors[0],marker='|',ms=6,zorder=2)
            ax.scatter(xp,y,s=45,marker='D',edgecolor=colors[1],
                       facecolor='white',linewidth=1.2,zorder=3)
            ax.scatter(x,y,s=23,marker='o',color=colors[0],zorder=4)
        for eta,y in [(.05,3.63),(.10,.02)]:
            ax.vlines(eta,y,y+2.72,lw=1,ls='--',color='#38566c',zorder=0)
        ax.set_yticks([6,5,4,2.35,1.35,.35],['Direct','Pooled','Conditional']*2)
        ax.set_xticks([0,.05,.10,.15],['0','0.05','0.10','0.15'])
        ax.set(xlim=(0,.158),ylim=(-.2,6.6),xlabel='Held-out cost')
        ax.axhline(3.2,lw=.7,color='#bdc9d1')
        ax.grid(axis='x',alpha=.14)
    handles=[Line2D([],[],color=colors[0],marker='o',ms=5,lw=1,label='Observed pairs and range'),
             Line2D([],[],color=colors[1],markerfacecolor='white',marker='D',ms=5,
                    lw=0,label='Product of marginals'),
             Line2D([],[],color='#38566c',ls='--',lw=1,label='Cost limit')]
    fig.legend(handles=handles,ncol=3,loc='outside lower center',frameon=False,fontsize=9)
    Path('figures').mkdir(exist_ok=True)
    fig.savefig('figures/observations.png',dpi=200,facecolor='white',bbox_inches='tight',pad_inches=.12)
    fig.savefig('../observations.pdf',bbox_inches='tight',pad_inches=.04)
    plt.close(fig)

if __name__=='__main__':
    draw()
