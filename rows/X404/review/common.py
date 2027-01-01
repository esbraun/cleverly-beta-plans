"""Each restricted difference, its tests and moved endpoints, on the unit grid and in other units.

Run in cleverly-tmle with PYTHONPATH=src:. after `git apply one-factor.patch`. Without the patch every mover or skew_t row differs."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'probes'))
from check import *
from cleverly.estimators.serialize import dumps, loads
from cleverly.inference import interval_reference
from dataclasses import replace
key3="rmst_regimen[always vs never @ t=3]"
def all_of(x,d):
    t=x._plugin_wald_test(None); r=interval_reference(x,level=.9)
    t2=x._plugin_wald_test(.1*d)
    o=interval_reference(x,level=.9,psi=.1*d,std_error=.2*d)
    return np.array([x.psi/d,x._plugin_std_error()/d,*np.array(x.plugin_interval)/d,t.statistic,t.pvalue,t2.pvalue,r.lower/d,r.upper/d,o.lower/d,o.upper/d,x._hidden/d/d,x._added/d/d]),(x.interval_scale,x.inference,x.effective_df is None, x.support.label)
worst={}
def cmp(lab,x,y,d):
    a,ma=all_of(x,1);b,mb=all_of(y,d)
    g=np.nanmax(abs(a-b)); print(lab,d,ma,'SAME' if ma==mb else mb,'gap %.2e'%g, 'nan' if (np.isnan(a)!=np.isnan(b)).any() else '',flush=True)
OPT=dict(OPTS,n_folds=5,random_state=40491987)
def go(lab,data=None,P={"never":0,"always":1},tau=2,ds=(7,1/7,365.25),raw=None,n=140,**o):
    opt=OPT|o
    try:
        if data is None and raw is None: a=LTMLE(P,restricted_horizons=(tau,),**opt).fit(make_longitudinal_survival(n=n,seed=40491988)[0],**COLS)
        elif raw is not None: a=LTMLE(P,restricted_horizons=(tau,),**opt).fit(raw[0],**raw[1])
        else: a=LTMLE(P,restricted_horizons=(tau,),**opt).fit(data)
    except Exception as e: print(lab,type(e).__name__,str(e)[:150]);return
    L=list(P); k=f"rmst_regimen[{L[1]} vs {L[0]} @ t={tau}]"
    if k not in a.estimates: print(lab,[q for q in a.estimates]); return
    for d in ds:
        g=tuple(d*i for i in range(1,a.data.n_times+1))
        b=LTMLE(P,restricted_horizons=(g[tau-1],),**opt).fit(replace(a.data,time_grid=g))
        kb=[q for q in b.estimates if q.startswith('rmst') and ' vs ' in q][0]
        cmp(lab,a.estimates[k],b.estimates[kb],d)
        cmp(lab+' rmtl rev',a.rmtl(L[0],tau,versus=L[1]),b.rmtl(L[0],g[tau-1],versus=L[1]),d)
        cmp(lab+' saved',a.estimates[k],loads(dumps(b)).estimates[kb],d)
    return a
