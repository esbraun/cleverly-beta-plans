"""Paired: clustered stratum SEs at whole-fit mass (base), own mass with m=J, own mass with m=J_s."""
import sys, warnings; sys.path.insert(0,'/home/user/cleverly-tmle')
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from tests.studies import few_cluster_point_estimands as S
from cleverly.inference.cluster import cluster_sums, influence_variance
def var(curve, cl, mass, own):
    s=cluster_sums(curve,cl); m=cluster_sums(mass,cl); p=m/m.sum()
    t=(s-p*s.sum())/(1-p)
    J=s.size if not own else int(((m>0)|(np.abs(s)>0)).sum())
    return (J-1)/J*np.sum(t**2)/curve.size**2
def one(a):
    fit,opt,law,J,r=a
    warnings.simplefilter('ignore')
    fr=S.draw(law,J,opt,S.draw_seed(law,opt,J,r,'x187-probe'))
    try: res=S.fit_result(fit,opt,law,fr,J)
    except Exception as e: return [dict(fit=fit,opt=opt,law=law,J=J,r=r,est='ERR:'+type(e).__name__)]
    tr=S.truths(opt,S.law(law)); d=res.data
    cl=np.asarray(d.cluster); st=np.asarray(d.strata); A=np.asarray(d.treatment)
    out=[]
    for n,e in res.estimates.items():
        if '[S_' not in n or n.split('[')[0] in('rr','or'): continue
        lab=n[n.index('[')+1:-1]; code=[c for c in range(d.n_strata) if d.stratum_label(c)==lab][0]
        z=(st==code).astype(float); stem=n.split('[')[0]
        z=z*(A==1) if stem=='att' else z*(A==0) if stem=='atc' else z
        whole=(A==1).astype(float) if stem=='att' else (A==0).astype(float) if stem=='atc' else np.ones(st.size)
        c=np.asarray(e.influence_curve); v0=var(c,cl,whole,False)
        base=influence_variance(c,cl,None if stem not in('att','atc') else whole)
        out.append(dict(fit=fit,opt=opt,law=law,J=J,r=r,est=stem,b=base,vJ=var(c,cl,z,False),vS=var(c,cl,z,True),
          rep=e.variance,df=e.reference_df,err=e.psi-tr[n]))
    return out
if __name__=='__main__':
    R=int(sys.argv[1]); jobs=[(f,o,l,J,r) for f in sys.argv[2].split(',') for o in('stratum_row','stratum_cluster') for l in S.STRATA_LAWS for J in(15,30) for r in range(R)]
    with ProcessPoolExecutor(4) as p: rows=[x for q in p.map(one,jobs,chunksize=20) for x in q]
    d=pd.DataFrame(rows); d.to_parquet('/tmp/x187/probe.parquet')
    print(d[d.est.str.startswith('ERR')].groupby(['fit','est']).size())
    d=d[~d.est.str.startswith('ERR')]
    from scipy import stats
    lev=d.rep/d.b; q=stats.t.ppf(.975,d.df.astype(float))
    for k in('b','vJ','vS'): d['c_'+k]=(d.err.abs()<=q*np.sqrt(d[k]*lev)).astype(float)
    d['rJ']=np.sqrt(d.vJ/d.b); d['rS']=np.sqrt(d.vS/d.b)
    g=d.groupby(['fit','opt','law','J',d.est.where(d.est.isin(['att','atc']),'other')])
    t=g.agg(n=('b','size'),nan=('df',lambda x:x.isna().mean()),rJ=('rJ','mean'),rJmin=('rJ','min'),rS=('rS','mean'),rSmin=('rS','min'),rSmax=('rS','max'),cb=('c_b','mean'),cJ=('c_vJ','mean'),cS=('c_vS','mean'))
    # SE ratio against empirical SD
    d['e2']=d.err**2
    w=d.groupby(['fit','opt','law','J',d.est.where(d.est.isin(['att','atc']),'other')])
    print(t.round(3).to_string())
