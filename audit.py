"""Independent labelled Gaussian audits. True values are used only for evaluation."""
import csv
import numpy as np
from scipy.special import ndtr
from frontier import audit_radius

def run(repeats=500):
    rng=np.random.default_rng(20261221)
    # Theta_k rejects everything below a score threshold. A lower threshold
    # covers direct release plus trial. Endpoints allow empty and full sets.
    thresholds=np.r_[np.inf,np.arange(4.,-4.01,-.05),-np.inf]
    p,q=ndtr(1-thresholds),ndtr(-thresholds)
    i,j=np.triu_indices(len(p))
    def rates(x,y):
        return np.array([.1*x[i]+.9*x[j],.9*y[i]+.1*y[j],x[j]-x[i],y[j]-y[i]])
    truth=rates(p,q)
    caps=np.array([.05,.5,.3])
    with open('audit.csv','w',newline='') as fout:
        out=csv.writer(fout)
        out.writerow(['n','rep','rule','U0','U1','J0','J1','violation','lower'])
        for n in (1000,10000):
            err=audit_radius(n)
            records=[]
            for rep in range(repeats):
                def empirical(mean):
                    sample=np.sort(rng.normal(mean,1.,n))
                    return 1-np.searchsorted(sample,thresholds)/n
                est=rates(empirical(1.),empirical(0.))
                for safe in (0,1):
                    target=caps-safe*np.array([err,2*err,2*err])
                    eligible=np.all(est[1:]<=target[:,None]+1.e-14,axis=0)
                    idx=np.argmax(np.where(eligible,est[0],-np.inf))
                    values=truth[:,idx]
                    violated=int(np.any(values[1:]>caps+1e-12))
                    lower=max(0.,est[0,idx]-err)
                    records.append([safe,values[0],violated,lower])
                    out.writerow([n,rep,'tightened' if safe else 'plug-in',*values,violated,lower])
            print('n, tightened, mean utility, failure rate, mean lower bound')
            print(n,np.array(records).reshape(-1,2,4).mean(axis=0))

if __name__=='__main__':
    run()
