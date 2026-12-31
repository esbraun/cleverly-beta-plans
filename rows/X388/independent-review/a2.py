import warnings; warnings.simplefilter('ignore')
from reproduce import *
import cleverly.msm as M
if not hasattr(M,'_refined'): import trial; trial.enable()
O=[cases['K'],cases['birth'],cases['year'],(20000.13,1),(45000.13,1),(0,1e-12),(0,1e12)]
def go(kind,m,s):
    if kind in('effect','msm'): return fit(kind,m,s)
    r=np.random.default_rng(7); z,w=r.normal(size=(2,1200)); a=r.binomial(1,.5,1200)
    y=r.binomial(1,1/(1+np.exp(-(-1+.3*w+.2*z+a*(.5+.4*z)))))
    wt=np.where(np.arange(1200)%7==0,0.,r.uniform(.5,2,1200))
    d=pd.DataFrame(dict(Y=y,A=a,V=m+s*z,W=w,wt=wt))
    L=lambda:make_pipeline(StandardScaler(),LogisticRegression())
    k=dict(effect_modification=EffectModification(Linear(['V']),Modifiers(['V']),'log_ratio')) if kind=='ratio' else dict(msm=MSM.linear(modifiers=('V',),link='log' if kind=='log' else 'logit'))
    if kind=='cv': k.update(cross_fit=True,n_folds=4)
    return TMLE(random_state=3,simultaneous=False,outcome_learner=L(),treatment_learner=L(),**({'cross_fit':False}|k)).fit(d,outcome='Y',treatment='A',covariates=['V','W'],weights='wt').single()
for kind in ['effect','msm','ratio','log','cv']:
    ref=None
    for m,s in [(0,1)]+O:
        try:
            x=go(kind,m,s); e=list(x.estimates.values())[-1]
            v=np.r_[e.psi,e.ci]*s; ic=e.influence_curve*s
            if ref is None: ref=(v,ic,e.std_error)
            print(kind,m,s,np.round(v,5),'move/SE %.1e'%(max(abs(v-ref[0]))/ref[2]),'curve %.1e'%max(abs(ic-ref[1])),e.support.label,flush=True)
        except Exception as ex: print(kind,m,s,type(ex).__name__,str(ex)[:160],flush=True)
