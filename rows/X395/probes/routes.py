"""Route smoke on the pinned base. Apply only to actual arm RR in this script."""
from reproduce import fit, Path, np, pd, TMLE, LogisticRegression
from cleverly.estimators.serialize import dumps,loads
from cleverly.inference.delta import skew_widened_ci
from dataclasses import replace
from scipy.optimize import brentq
import warnings
def proto(e,clustered=False):
    if (clustered or not e.supplies_inference or e.n_clusters!=e.n or e.reference_df is not None
        or e.curve_t_reference or e.replicate is not None or e.acceleration is None
        or 2*abs(e.acceleration)<=e.plugin_std_error):
        return e.plugin_interval
    df=min(e.effective_df or np.inf,max(5,e.small_sample_df))
    return np.exp(skew_widened_ci(e.log_psi,e.plugin_std_error,e.alpha,
        df=df,acceleration=e.acceleration,margin=e.residual_margin))
def show(name,e):
    print(name,e.support.label,e.inference, '%.7g'%e.psi,
          np.round(e.plugin_interval,7),np.round(proto(e,name in ('cluster','singleton')),7),
          e.acceleration,e.plugin_std_error)
def one(i=2,repeat=1):
    e,w,r,(W,A,Y)=fit(i,repeats=repeat,targets=('rr','ey','or'))
    r=r.single()
    show('native',e)
    u,v='ey[1]','ey[0]'
    for tag,obj in [('ratio',r.ratio(u,v)),('reverse',r.ratio(v,u)),
        ('custom (same curve comparator only)',r.contrast(lambda p:p[0]/p[1],[u,v],scale="ratio",
         gradient=lambda p:np.array([1/p[1],-p[0]/p[1]**2]))),
        ('loaded',loads(dumps(r)).estimates[e.name])]:
        show(tag,obj)
    print("OR",r.estimates['or'].plugin_interval)
    if repeat==1:
        def gap(alpha):
            l,h=proto(replace(e,alpha=alpha))
            return min(1-l,h-1)
        print('p',e.pvalue,brentq(gap,1e-6,.999999))
        for alpha in [.2,.1,.05,.01,.001]:
            m=replace(e,alpha=alpha)
            show('alpha '+str(alpha),m)
        for a in [0.0,e.plugin_std_error/2,np.nextafter(e.plugin_std_error/2,np.inf),-e.acceleration]:
            m=replace(e)
            object.__setattr__(m,'acceleration',a)
            show('cut',m)
        for name,kwargs,settings in [
            ('weight0',{'weights':'w'},{}),('scaled',{'weights':'v'},{}),
            ('cluster',{'id':'c'},{}),('singleton',{'id':'row'},{}),
            ('fold',{},dict(targeting_scheme="fold")),('in_sample',{},dict(cross_fit=False)),
            ('cv',{},dict(cv_evaluation=True)),('constant_arm',{},{}),('all_one',{},{}),
            ('short',{},dict(max_iter=1,step_size=.1)),('bootstrap',{},dict(n_bootstrap=5))]:
            n=len(A)
            D=pd.DataFrame(dict(Y=Y,A=A,W=W,w=(np.arange(n)%7!=0).astype(float),
                 v=100.*(np.arange(n)%7!=0),c=np.arange(n)//4,row=np.arange(n)))
            if name=='constant_arm': D.loc[A==1,"Y"]=1
            if name=='all_one': D.Y=1
            def lr(): return LogisticRegression(C=1e6,max_iter=500)
            try:
                m=TMLE(outcome_learner=lr(),treatment_learner=lr(),random_state=i,
                    n_folds=5,estimands=('rr',),simultaneous=False,**settings)
                o=m.fit(D,treatment='A',outcome='Y',covariates=['W'],**kwargs).single()
                show(name,o.estimates['rr'])
                if name=='weight0':
                    out,_=m.retarget(o.data,o.repeats[0].nuisance,estimands=('rr',))
                    show("retarget",out['rr'])
            except Exception as err: print(name,type(err).__name__,str(err)[:125])
if __name__=='__main__':
    warnings.filterwarnings('ignore')
    one()
    one(repeat=3)
