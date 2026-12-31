"""Own inputs: clusters, zero weights, constant outcome, contrast of two coefficients at the centre. Simpler form against unit 1; pass-panel bytes to a file."""
import warnings,sys,hashlib; warnings.simplefilter('ignore')
from reproduce import *
import cleverly.msm as M
from sklearn.linear_model import LinearRegression
alt=hasattr(M,'_refined')
out0=''
def go(m,s,kind,out='c',**o):
    r=np.random.default_rng(11); n=1200; z,w=r.normal(size=(2,n)); a=r.binomial(1,.5,n)
    y={'c':.3*w+.2*z+a*(.5+.4*z)+r.normal(size=n),'k':np.full(n,3.)}[out]
    d=pd.DataFrame(dict(Y=y,A=a,V=m+s*z,W=w,g=np.arange(n)%12,wt=np.where(np.arange(n)%5==0,0,r.uniform(.2,3,n)),S=np.arange(n)%2))
    k=dict(msm=MSM.linear(modifiers=('V',))) if kind=='msm' else dict(effect_modification=EffectModification(Linear(['V']),Modifiers(['V']),'difference'))
    f={'id':'g'} if o.pop('cl',0) else {}
    if o.pop('w',0): f['weights']='wt'
    if o.pop('st',0): f['strata']=['S']
    k.update(cross_fit=False); k.update(o)
    return TMLE(random_state=3,simultaneous=False,outcome_learner=make_pipeline(StandardScaler(),LinearRegression()),treatment_learner=make_pipeline(StandardScaler(),LogisticRegression()),**k).fit(d,outcome='Y',treatment='A',covariates=['V','W']+(['S'] if 'strata' in f else []),**f).single()
cfg={'clusters12':dict(cl=1),'zero weights':dict(w=1),'constant y':dict(out='k'),'clusters+weights+boot':dict(cl=1,w=1,n_bootstrap=40),'strata':dict(st=1),'cv folds':dict(cross_fit=True,n_folds=5,repeats=2)}
for kind in ('effect','msm'):
  for name,o in cfg.items():
    ref=None
    for m,s in [(0,1),(30,1)]+([cases['K'],(20000.13,1),(0,1e12)] if alt else []):
        try:
            out0=o.get('out','c'); x=go(m,s,kind,**o); E=list(x.estimates.values()); e=E[-1]
            c=np.array(e.influence_curve)*s; q=[e.psi*s,*(np.array(e.ci)*s if out0!='k' else []),*(np.array(e.bootstrap.ci)*s if o.get('n_bootstrap') else [])]
            b0,b1=(E[0],E[-1]) if kind=='effect' and name!='strata' else (E[-2],E[-1])
            if kind=='effect' and name!='strata': cen=(b0.influence_curve+m*b1.influence_curve); q+= [b0.psi+m*b1.psi, cen.std()]
            q=np.array(q,float)
            if (m,s) in [(0,1),(30,1)]: print('HASH',kind,name,m,hashlib.md5(b''.join(np.asarray(v.psi).tobytes()+(b'' if out0=='k' else np.asarray(v.ci).tobytes())+np.asarray(v.influence_curve).tobytes() for v in E)).hexdigest())
            if ref is None: ref=q
            elif alt: print(kind,name,m,s,'max move %.1e'%np.nanmax(abs(q-ref)) if not np.isnan(q).all() else 'nan', 'SE %.3g'%(e.std_error*s if out0!='k' else 0),flush=True)
        except Exception as ex: print(kind,name,m,s,type(ex).__name__,str(ex)[:130],flush=True)
