import sys,warnings,numpy as np,pandas as pd,time; warnings.simplefilter('ignore')
from scipy.stats import t as T, beta
from tests.studies import few_cluster_longitudinal_designs as S
law=S.law
dn,J,reps=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); d=law.DESIGNS_BY_NAME[dn]; tr=S.estimand_truths(dn); E={e.name:e for e in S.estimands(dn)}
q=T.ppf(.975,J-2); rows=[]
def flush():
    x=pd.DataFrame(rows); x.to_pickle(f'/tmp/x340-ireview/fc_{dn}_{J}.pkl')
for rep in range(reps):
    fr=law.draw(d,J,'equal40',S.draw_seed(dn,'equal40',J,rep,S.PROPERTY_STREAM),latent='scaled')
    for fit in S.fits_of(d,J):
        if S.mechanism_of(fit)!='estimated': continue
        try: r,_=S.fit_draw(d,fr,J,S.family_of(fit),'estimated')
        except Exception: continue
        by={(f.regimen.label,f.cause,f.horizon):r._max_truncated(f)[0] for f in r.fits.values()}
        for n,e in r.estimates.items():
            if n not in tr: continue
            ix=r.parameter_index[n]; s=max(by[(l,ix[1],ix[2])] for l in ix[0].split(' vs '))
            rows.append(dict(fit=fit,name=n,kind=E[n].kind,rep=rep,old=s>.05,new=e.inference=='truncated_cumulative_plugin',shown=e.supplies_inference,R=e.bound_ratio,clip=s,cov=abs(e.psi-tr[n])<=q*e.plugin_std_error,libcov=(e.ci[0]<=tr[n]<=e.ci[1]) if e.supplies_inference else False))
    if rep%50==49: flush()
flush()
x=pd.DataFrame(rows)
for (f,n,k),g in x.groupby(['fit','name','kind']):
    nw=g.new&~g.old&(g.R>0); m=len(g); c=nw.sum()
    print(f[:28],n,k,'n',m,'old withheld %.3f new %.3f | newly (no raw0) %.3f lower95 %.3f cover %.3f | cov old rule(withheld=miss) %.3f new rule %.3f'%(g.old.mean(),g.new.mean(),c/m,beta.ppf(.025,c,m-c+1) if c else 0,g[nw]['cov'].mean() if c else np.nan,(g['cov']&~g.old).mean(),(g['cov']&~g.new).mean()),flush=True)
