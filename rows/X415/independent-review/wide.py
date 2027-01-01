"""Every route by S (shuffle), W (weights x7), Z (append weight-0 rows), U (covariate units), E (weight col order-free)."""
import sys,time,warnings,dataclasses,inspect
from unittest.mock import patch
import numpy as np, pandas as pd
import check as ck, cleverly as c
from sklearn.linear_model import LogisticRegression as LR
import cleverly.learners.crossfit as cf
STATE=dict(mode=None,perm=None,n0=None)
def wrapf(orig):
    def f(n,*a,**k):
        m=STATE
        if m['mode'] is None or n!=m['N']: return orig(n,*a,**k)
        k=dict(k)
        sig=inspect.signature(orig); b=sig.bind(n,*a,**k); d=dict(b.arguments)
        p=m['perm']; n0=m['n0']
        if m['mode']=='S': back=np.argsort(p); fwd=lambda z:z[p]
        else: back=np.arange(n0); fwd=lambda z:np.r_[z,np.zeros(n-n0,z.dtype)]
        for q in ('stratify','cluster'):
            if d.get(q) is not None: d[q]=np.asarray(d[q])[back]
        d['n']=n0
        r=orig(**d); return cf.Folds(fwd(np.asarray(r.assignment)),r.n_folds)
    return f
ps=[]
import pkgutil,importlib
for mi in pkgutil.walk_packages(c.__path__,'cleverly.'):
    try: importlib.import_module(mi.name)
    except Exception: pass
O=dict(make_folds=cf.make_folds,random_partition=cf.random_partition)
for name,mod in list(sys.modules.items()):
    if not name.startswith('cleverly'): continue
    for a,o in O.items():
        if getattr(mod,a,None) is o and not (name.endswith('learners.crossfit') and a=='random_partition'):
            setattr(mod,a,wrapf(o))
# unit-free logistic fits
if 1:
    of,op,od,opr=LR.fit,LR.predict_proba,LR.decision_function,LR.predict
    def fit(self,X,y,sample_weight=None):
        X=np.asarray(X,float); w=sample_weight
        self._m=np.average(X,axis=0,weights=w); s=np.sqrt(np.average((X-self._m)**2,axis=0,weights=w)); self._s=np.where(s>0,s,1.)
        self.tol=1e-11; self.max_iter=5000; self.C=np.inf
        return of(self,(X-self._m)/self._s,y,sample_weight=w)
    ST=STATE
    LR.fit=fit
    dec=lambda o:(lambda self,X:o(self,(np.asarray(X,float)-self._m)/self._s))
    LR.decision_function=dec(od)
    def pp(self,X):
        # decision_function patched already standardizes
        return op(self,X)
    def pr(self,X): return opr(self,X)
def units(d):
    d=d.copy()
    for k in d.columns:
        if k in ('W','W1','W2','W3','L2') : d[k]=3+8*d[k].astype(float)
    return d
def go(route,ch,side):
    owner=ck.seams.get(route,c.CausalStudy); attr='__init__' if owner is c.CausalStudy else 'fit'
    if route.startswith('exposure'): owner,attr=c,'rank_exposures'
    orig=getattr(owner,attr)
    def w(*a,**k):
        i=int(owner is not c); d=a[i].copy(); n=len(d)
        STATE.update(mode=None)
        wt=None
        if ch in 'WZ':
            d['wt_']=1.+np.arange(n)%3 if ch=='W' else 1.+(np.arange(n)%3); wt='wt_'
        if side:
            if ch=='S':
                p=np.random.default_rng(23).permutation(n); d=d.iloc[p].reset_index(drop=True); STATE.update(mode='S',perm=p,n0=n,N=n)
            if ch=='W': d.wt_*=7
            if ch=='Z':
                e=d.iloc[np.random.default_rng(5).choice(n,60,replace=False)].copy(); e['wt_']=0.
                d=pd.concat([d,e],ignore_index=True); STATE.update(mode='Z',n0=n,N=n+60,perm=None)
            if ch=='U': d=units(d)
        if wt:
            if owner is c.CausalStudy: k['design']=dataclasses.replace(k['design'],weights=wt)
            else: k['weights']=wt
        return orig(*a[:i],d,*a[i+1:],**k)
    try:
        with patch.object(owner,attr,w):
            if route=='sdr':
                from tests.unit import _capability_sweep_support as s
                import cleverly.longitudinal as l
                d,_=s.make_longitudinal(n=400,seed=12)
                return l.SDR({'always':1,'never':0},reference='never',**s._longitudinal_settings(n_folds=5)).fit(d,**s.LONGITUDINAL_COLUMNS)
            from tests.unit import _capability_sweep_support as s,_riesz_kinds as r
            return getattr(r if route.startswith('analytic') else s,'fit_'+route)()
    finally: STATE.update(mode=None)
def vec(e):
    if not hasattr(e,'psi'): return np.array([np.nan]*4)
    v=[e.psi,np.nan,np.nan,np.nan]
    if getattr(e,'supplies_inference',False):
        v=[e.psi,e.std_error,*(e.ci or (np.nan,np.nan))]
    return np.array(v,float)
def st(z): return tuple(str(getattr(z,a,None)) for a in('status','inference_status','inference'))+(str(getattr(getattr(z,'support',None),'label',None)),)
def one(route,ch):
    out=[]
    for side in (0,1):
        t=time.perf_counter()
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter('always')
            try: r=go(route,ch,side)
            except Exception as e: r=e
        out.append((r,sorted({x.category.__name__ for x in ws}),time.perf_counter()-t))
    (a,w,x),(b,v,y)=out; h='%-28s %s %.1fs '%(route,ch,x+y)
    if isinstance(a,Exception) or isinstance(b,Exception):
        return h+' | '.join(type(z).__name__+': '+str(z)[:110].replace('\n',' ') if isinstance(z,Exception) else 'fit' for z in(a,b))
    fl=[]
    if w!=v: fl.append(('warn',sorted(set(w)^set(v))))
    if st(a)!=st(b): fl.append((st(a),st(b)))
    if hasattr(a,'in_sample'):
        n=len(a.in_sample); q=np.asarray(b.in_sample)
        if ch=='S': q=q[np.argsort(np.random.default_rng(23).permutation(n))]
        g=np.max(abs(np.asarray(a.in_sample)-q[:n])); ra=rb=None; gs=0
    else:
        u,z=ck.read(a),ck.read(b); g=gs=0
        if set(u)!=set(z): fl.append('keys')
        for k in u:
            if k not in z: continue
            m,n=vec(u[k]),vec(z[k])
            if st(u[k])!=st(z[k]): fl.append((k,st(u[k]),st(z[k])))
            sc=m[1] if m[1]>0 else 1
            g=max(g,abs(m[0]-n[0])/sc)
            if np.isfinite(m[1])!=np.isfinite(n[1]): fl.append((k,'withheld one side'))
            elif np.isfinite(m[1]):
                if ch=='Z':
                    N=len(a.data.frame) if False else None
                    gs=max(gs,abs(n[1]/m[1]-1))
                else: gs=max(gs,np.nanmax(abs(m-n)[1:])/sc)
    return h+'psi %.2g  se/ci %.2g %s'%(g,gs,str(fl)[:300])
if __name__=='__main__':
    for r in sys.argv[2].split(','):
        for ch in sys.argv[1]: print(one(r,ch),flush=True)
