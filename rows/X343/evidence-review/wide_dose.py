"""The same gap on a longitudinal working model: LTMLE(msm=) on two nodes, never and always, model 1, d, v, 2,000 rows, 48 high doses of
.9 to 1, the others uniform on 0 to <top>, risk <r0> + <slope> v. usage: wide_dose.py <probes> <draws> <out.csv> <top_r0_slope,...>"""
import sys,warnings; warnings.simplefilter('ignore')
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np,pandas as pd; from joblib import Parallel,delayed
def one(law,s,pr):
    warnings.simplefilter('ignore'); sys.argv[1]=pr; import rules,sim; c,r0,b=map(float,law.split('_')); n=2000;k=48; r=np.random.default_rng(s)
    v=r.uniform(0,c,n); v[:k]=r.uniform(.9,1,k); a=r.binomial(1,.5,n)*1.; a2=r.binomial(1,.5,n)*1.; y=r.binomial(1,r0+b*v)*1.; f=pd.DataFrame(dict(V=v,X=r.normal(size=n),A=a,A2=a2,Y=y))
    sim.SC=1.; sim.CL=None
    try: o=sim.summ(sim.fit(f,lambda d,m:[np.ones(n),np.full(n,d),m['V']],('1','d','v'),'identity',('V','X'),None,1),np.eye(3)[[2]],[b])[0]
    except Exception as e: return dict(law=law,err=repr(e)[:150])
    return dict(law=law,silent=len(set(y[:k][a[:k]==a2[:k]]))<2,**o)
if __name__=='__main__':
    import wide_dose as X
    t=pd.DataFrame(Parallel(3)(delayed(X.one)(l,s,sys.argv[1]) for l in sys.argv[4].split(',') for s in range(int(sys.argv[2])))); t.to_csv(sys.argv[3],index=False)
    t=t[t.shown.fillna(False).astype(bool)]; t['cov']=t['cov'].astype(float); q=lambda d:f"{len(d)}: {d['cov'].mean():.3f}" if len(d) else '0'
    for l,d in t.groupby('law'):
        z=d.silent.astype(bool); w=d['c0.9']>.1; g=d['c1.9']>.1; print(l,'today',q(d),'| plan withholds',q(d[w]),'keeps',q(d[~w]),'| silent and kept',q(d[z&~w]),'| gap rule withholds',q(d[g]),'keeps',q(d[~g]),'| varying withheld by it',int((g&~z).sum()),'of',int((~z).sum()))
