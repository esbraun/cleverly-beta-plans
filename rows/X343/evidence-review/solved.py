"""Finding 1, the fix on one cause: the leading rows of oth.hazone read by the plan's weight, and by the solved loading over w max H.
usage: solved.py <probes dir> <law:draws,...>"""
import sys; sys.path.insert(0,sys.argv[1])
import warnings,numpy as np,pandas as pd
from joblib import Parallel,delayed
def one(name,seed):
    import oth,sim; warnings.simplefilter('ignore')
    if not hasattr(sim,'_s'): sim._s=sim.share2
    K={}
    def both(B,rep):
        data,model,fits=oth.M_CAP(); w=np.asarray(data.weights,float); N=[]
        for t,(l,e,q,y,s2) in enumerate(B,1):
            h=np.zeros(data.n)
            for f in fits:
                z=[k for k in f.scored_nodes if k.time==t][0]; h=np.maximum(h,np.abs(z.clever)*z.trained_on)
            live=h>0; assert live.sum()==len(l),'rows'
            N.append((e/(w*h)[live],e,q,y,s2))
        K['s']=sim._s(N,rep)[-1]; return sim._s(B,rep)
    sim.share2=both; o=oth.hazone(name,seed)[0]; sim.share2=sim._s
    return dict(law=name,err=o.get('err')) if o['coef']<0 else dict(law=name,shown=bool(o['shown']),cov=float(o['cov']),plan=o['c0.9'],solved=K['s'],const=o.get('const'))
if __name__=='__main__':
    import solved as X
    J=[(a.split(':')[0],int(a.split(':')[1])) for a in sys.argv[2].split(',')]
    t=pd.DataFrame(Parallel(4)(delayed(X.one)(l,s) for l,n in J for s in range(n))); t.to_csv('solved.csv',index=False)
    if 'err' in t: print(t.err.value_counts().to_string())
    q=lambda d:f"{len(d)}: {d['cov'].mean():.3f}" if len(d) else '0'
    for l,d in t[t.shown.notna()].groupby('law',sort=False):
        d=d[d.shown.astype(bool)]; print(l,'| today',q(d),'| plan withholds',q(d[d.plan>.1]),'| solved withholds',q(d[d.solved>.1]),'| changed',int(((d.plan>.1)!=(d.solved>.1)).sum()))
