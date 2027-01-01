import sys,inspect,warnings
import numpy as np, pandas as pd, wide as w, check as ck, cleverly as c
from unittest.mock import patch
import cleverly.learners.crossfit as cf
REC=[]; N=[0]
# record every assignment at full n
oF=cf.Folds.__post_init__
def pi(self):
    oF(self)
    if REC is not None and len(self.assignment)==N[0]: REC.append(np.asarray(self.assignment).copy())
cf.Folds.__post_init__=pi
def go(route,P):
    owner=ck.seams.get(route,c.CausalStudy); attr='__init__' if owner is c.CausalStudy else 'fit'
    if route.startswith('exposure'): owner,attr=c,'rank_exposures'
    o=getattr(owner,attr); box={}
    def f(*a,**k):
        i=int(owner is not c); d=a[i].copy(); N[0]=len(d); box['d']=d
        if P is not None: d=d.iloc[P].reset_index(drop=True)
        return o(*a[:i],d,*a[i+1:],**k)
    with patch.object(owner,attr,f):
        from tests.unit import _capability_sweep_support as s,_riesz_kinds as r
        if route=='sdr':
            import cleverly.longitudinal as l
            return l.SDR({'always':1,'never':0},reference='never',**s._longitudinal_settings(n_folds=5)).fit(s.make_longitudinal(n=400,seed=12)[0],**s.LONGITUDINAL_COLUMNS),box['d']
        return getattr(r if route.startswith('analytic') else s,'fit_'+route)(),box['d']
warnings.simplefilter('ignore')
for r in sys.argv[1].split(','):
    REC.clear(); a,d=go(r,None); cols=[x for x in REC]
    lab=[x for x in d.columns if set(pd.unique(d[x].dropna()))<={0,1}]
    key=pd.DataFrame({str(i):x for i,x in enumerate(cols)}).assign(**{z:d[z].fillna(-1).to_numpy() for z in lab})
    P=np.arange(len(d)); 
    for _,ix in key.groupby(list(key.columns)).indices.items() if len(key.columns) else [(0,P)]: P[ix]=ix[::-1]
    b,_=go(r,P); u,z=ck.read(a),ck.read(b); g=0
    if hasattr(a,'in_sample'): g=np.max(abs(np.asarray(a.in_sample)[P]-np.asarray(b.in_sample)))
    for k in u:
        m,n=w.vec(u[k]),w.vec(z[k]); g=max(g,np.nanmax(abs(m-n))/(m[1] if m[1]>0 else 1))
    print('%-28s moved %d/%d cells %d gap %.2g'%(r,(P!=np.arange(len(P))).sum(),len(P),len(key.drop_duplicates()),g),flush=True)
