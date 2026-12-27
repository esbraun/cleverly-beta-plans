# replay.py DESIGN CLUSTERS DRAWS SIZES: the few-cluster study's property stream, estimated mechanism, R and the reach
import sys,warnings,os; warnings.simplefilter('ignore'); sys.path[:0]=['.','/tmp/ev']
import pandas as pd; from cap3 import caps; from scipy.stats import t as T
from cleverly import _inference_status as I
from tests.studies import few_cluster_longitudinal_designs as S
law=S.law; dn,J,reps,size=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
d=law.DESIGNS_BY_NAME[dn]; tr=S.estimand_truths(dn); E={e.name:e for e in S.estimands(dn)}; q=T.ppf(.975,J-2); rows=[]; bad=0
for rep in range(reps):
    fr=law.draw(d,J,size,S.draw_seed(dn,size,J,rep,S.PROPERTY_STREAM),latent='scaled')
    for fit in S.fits_of(d,J):
        if S.mechanism_of(fit)!='estimated': continue
        try: r,_=S.fit_draw(d,fr,J,S.family_of(fit),'estimated')
        except Exception as e: bad+=1; continue
        by={(f.regimen.label,f.cause,f.horizon):r._max_truncated(f)[0] for f in r.fits.values()}; low=any(x.bound_ratio is not None and x.bound_ratio<.95 for x in r.estimates.values()); K=caps(r) if low else {}
        for n,e in r.estimates.items():
            if n not in tr: continue
            ix=r.parameter_index[n]; s=max(by[(l,ix[1],ix[2])] for l in ix[0].split(' vs '))
            rows.append(dict(design=dn,J=J,size=size,family=S.family_of(fit),kind=E[n].kind,name=n,i=rep,R=e.bound_ratio,cap=K[n]['max'] if n in K else 0.,clip=s,cov=int(abs(e.psi-tr[n])<=q*e.plugin_std_error)))
os.makedirs('/tmp/ev/replay',exist_ok=True); pd.DataFrame(rows).to_parquet(f'/tmp/ev/replay/{dn}_{J}_{size}.parquet'); print(dn,J,size,'refused',bad,flush=True)
