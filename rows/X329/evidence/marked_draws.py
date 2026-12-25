"""Marked against unmarked draws of ovb-limit-default-level, for the S5 z=1 and S4 stratum values, and the always-control
value of the same draws. `warn.py CELL START STOP`; the arm-by-arm label is the one the study stored."""
import os,sys,time,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore"); sys.path[:0]=[os.getcwd()]
import numpy as np,pandas as pd
from multiprocessing import Pool
from cleverly.interventions import Static
from tests.studies import ovb_limit_default_level as d,ovb_limit_default_level_properties as dp
from tests.studies import _learned_rule_ovb_limits_law as law
from tests.studies import _learned_rule_strata_law as st,_learned_rule_intermediate_law as im
from tests.studies.evidence.seeds import stream_seed
C=sys.argv[1]; MAJ=0 if C=="S5" else 1; LAB="z1" if C=="S5" else "s2"  # the arm the rule mostly gives
def go(f,seed,extra):
    if C=="S4":
        e=st.estimator(seed,law.STRATA_SETTING)
        if extra: e.interventions=[Static(MAJ,name="s0")]
        col={"weights":st.strata.WEIGHT} if st.LAWS[law.STRATA_SETTING].weighted else {}
        return e.fit(f,outcome="Y",treatment="A",covariates=list(st.strata.COVARIATES),strata=["S"],**col).single()
    e=im.estimator(im.declared_learner(),seed)
    if extra: e.interventions=[Static(MAJ,name="s0")]
    return e.fit(f,outcome="Y",treatment="A",covariates=list(im.COVARIATES),intermediate="Z")
def one(i):
    f=dp._draw((C,i,0)); r=go(f,stream_seed(d.STUDY,"fold_partition","property",C,i),True); out=[]
    for p in law.PARAMETERS[C]:
        if p.label!=LAB: continue
        s=law.split_rules(C,r,p.level); t=law.parameter_truth(C,p,s).value; g=law.grid_of(C,p)
        q=law.result_of(r,C,p); x=q[p.name]
        n=[k for k in q.estimates if k.startswith("ey_known_regime[") and (p.stratum is None or f"S={p.stratum}" in k) and (p.stratum is not None or "S=" not in k)]
        assert len(n)==1,(list(q.estimates),n)
        y=q[n[0]]; t0=g.value(g.onehot(np.full(g.mass.size,MAJ,int)),p.stratum)
        # treated share of the rule under the law, and treated followers
        w=g.rows(p.stratum); share=float((w*law.combined_regime(g,s)[:,1]).sum()/w.sum())
        v=np.asarray(q.nuisance.regimes.values,float); j=next(int(c) for c,n_ in q.nuisance.regimes.labels.items() if n_=='learned rule'); v=v[:,:,j]
        m=np.ones(len(v),bool) if p.stratum is None else np.array([f'S={p.stratum}'==q.data.stratum_label(int(c)) for c in q.data.strata])
        out.append(dict(i=i,real=round(1-v[m].mean(0).max(),9),lab=p.label,psi=x.psi,se=x.std_error,lo=x.ci[0],hi=x.ci[1],lo0=y.ci[0],hi0=y.ci[1],theta=t,psi0=y.psi,se0=y.std_error,theta0=t0,share=share))
    return out
if __name__=="__main__":
    M,LOW,RAND=(int(x) for x in sys.argv[2:5]); t=time.time()
    q=pd.read_parquet("tests/canonical/ovb_limit_default_level/property-replicates.parquet",columns=["cell","replicate","estimate","truth","status"])
    q=q[q.cell.isin([f"{C}_{LAB}_{e}__default" for e in ("lower","upper")])]
    b=q.groupby("replicate").agg(mid=("estimate","mean"),theta=("truth","mean"),st=("status","first"))
    b["marked"]=b.st=="sparse_arm_plugin"
    y0=one(0)[0]["theta0"]; b["gap"]=(b.theta-y0).abs(); u=b[~b.marked]
    b["rand"]=b.index.isin(u.sample(RAND,random_state=329).index); b["low"]=b.index.isin(u.nsmallest(LOW,"gap").index)&~b.marked
    ids=(pd.read_pickle(sys.argv[5]).tolist() if len(sys.argv)>5 else b.index[(b.marked&(np.cumsum(b.marked)<=M))|b.low|b["rand"]].tolist()); print(C,len(ids),b.marked.sum(),b.gap.describe().to_dict(),u.gap.nsmallest(LOW).max(),flush=True)
    with Pool(4) as p: o=pd.DataFrame([r for l in p.imap_unordered(one,ids,chunksize=10) for r in l]).set_index("i")
    o=o.join(b[["mid","marked","low","rand"]]); print("theta diff",(o.theta-b.theta.reindex(o.index)).abs().max(),"psi diff",(o.psi-o.mid).abs().max())
    o.to_pickle(f"/tmp/warn2_{C}.pkl"); print(time.time()-t)
