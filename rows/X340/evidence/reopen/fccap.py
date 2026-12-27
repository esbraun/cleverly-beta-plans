# fcw.py DESIGN CLUSTERS DRAWS OUTCOME(right|mean): the study's fits at its bound and unclipped, on the property stream
import sys,warnings,numpy as np,pandas as pd,os; warnings.simplefilter('ignore')
sys.path.insert(0,'/tmp/ev'); from zlib_ import zstat
from cap import caps
from scipy.stats import t as T
from sklearn.dummy import DummyRegressor
from tests.studies import few_cluster_longitudinal_designs as S
law=S.law; dn,J,reps,mode=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
d=law.DESIGNS_BY_NAME[dn]; tr=S.estimand_truths(dn); E={e.name:e for e in S.estimands(dn)}; rows=[]; q=T.ppf(.975,J-2)
sub=S.subject
def subject(*a,**k):
    m=sub(*a,**k)
    if mode=='mean': m.outcome_learner=DummyRegressor(); m.pseudo_learner=DummyRegressor()
    if S_open[0]: m.g_bounds=(1e-12,1.0)
    return m
S_open=[False]; S.subject=subject
os.makedirs('/tmp/ev/capfc',exist_ok=True); out=f'/tmp/ev/capfc/{dn}_{J}_{mode}.parquet'
for rep in range(reps):
    fr=law.draw(d,J,'equal40',S.draw_seed(dn,'equal40',J,rep,S.PROPERTY_STREAM),latent='scaled')
    for fit in S.fits_of(d,J):
        if S.mechanism_of(fit)!='estimated': continue
        try:
            S_open[0]=False; r,_=S.fit_draw(d,fr,J,S.family_of(fit),'estimated')
            S_open[0]=True; o,_=S.fit_draw(d,fr,J,S.family_of(fit),'estimated')
        except Exception as e:
            if rep<2: print(repr(e)[:300],file=sys.stderr)
            continue
        by={(f.regimen.label,f.cause,f.horizon):r._max_truncated(f)[0] for f in r.fits.values()}
        K=caps(r)
        for n,e in r.estimates.items():
            if n not in tr or n not in o.estimates or n not in K: continue
            u=o.estimates[n]; ix=r.parameter_index[n]; s=max(by[(l,ix[1],ix[2])] for l in ix[0].split(' vs '))
            R,z,m=zstat(e.influence_curve,e.omitted_curve,r.data.cluster)
            rows.append(dict(cap=K[n]['rms'],capmax=K[n]['max'],mass=K[n]['mass'],fit=fit,name=n,est=E[n].kind,i=rep,R=e.bound_ratio,z=z,m=m,clip=s,cov=int(abs(e.psi-tr[n])<=q*e.plugin_std_error),open=int(abs(u.psi-tr[n])<=q*u.plugin_std_error),err=e.psi-tr[n],se=e.plugin_std_error,oerr=u.psi-tr[n],ose=u.plugin_std_error))
    if rep%50==49: pd.DataFrame(rows).to_parquet(out)
pd.DataFrame(rows).to_parquet(out)
