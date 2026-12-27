import sys,warnings,numpy as np,pandas as pd; warnings.simplefilter('ignore')
sys.path.insert(0,'/tmp/ev'); from zlib_ import zstat
from scipy.stats import t as T
from tests.studies import few_cluster_longitudinal_designs as S
law=S.law; dn,J,reps,size=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),(sys.argv[4] if len(sys.argv)>4 else 'equal40')
d=law.DESIGNS_BY_NAME[dn]; tr=S.estimand_truths(dn); E={e.name:e for e in S.estimands(dn)}; rows=[]; q=T.ppf(.975,J-2)
for rep in range(reps):
    fr=law.draw(d,J,size,S.draw_seed(dn,size,J,rep,S.PROPERTY_STREAM),latent='scaled')
    for fit in S.fits_of(d,J):
        if S.mechanism_of(fit)!='estimated': continue
        try: r,_=S.fit_draw(d,fr,J,S.family_of(fit),'estimated')
        except Exception: continue
        by={(f.regimen.label,f.cause,f.horizon):r._max_truncated(f)[0] for f in r.fits.values()}
        for n,e in r.estimates.items():
            if n not in tr: continue
            ix=r.parameter_index[n]; s=max(by[(l,ix[1],ix[2])] for l in ix[0].split(' vs '))
            R,z,m=zstat(e.influence_curve,e.omitted_curve,r.data.cluster)
            rows.append(dict(fit=fit,est=n,kind=E[n].kind,i=rep,R=e.bound_ratio,R2=R,z=z,m=m,clip=s,status=e.inference,cov=int(abs(e.psi-tr[n])<=q*e.plugin_std_error)))
import os; os.makedirs('/tmp/ev/fc',exist_ok=True)
pd.DataFrame(rows).to_parquet(f'/tmp/ev/fc/{dn}_{J}_{size}.parquet')
