"""Recorded primary draws: which intervals the plan's rule and the pooled-moment rule would hide."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]))
import numpy as np
from need_f import ok
from cleverly.learners.crossfit import random_partition
from tests.studies.evidence.seeds import replicate_seed,stream_seed
def alt(ws,m,V):
    q=ws/ws.mean(); c=(q**2).mean()-1
    return (1-2*q.max()/m+(1+c)/m)>=.8649*(1+V*c/m)
which=sys.argv[1]
if which!='ft':
    from tests.studies import fold_evaluated_strata as e, learned_rule_strata as l, _fold_evaluated_strata_law as L
    rec=e.STUDY if which=='e' else l.STUDY
    for sc in (['weighted','binary_weighted','unweighted'] if which=='e' else ['weighted','binary_steep_weighted','unweighted','binary_steep']):
        tot=np.zeros((2,4),int); lo=np.full(3,999)
        for r in range(2000):
            g=np.random.default_rng(replicate_seed(rec,sc,r)); s=L.stratum_of(g.uniform(-1,1,1000)); w=L.weight(g.binomial(1,.5,1000))
            if 'weighted' not in sc.replace('unweighted',''): w=np.ones(1000)
            j=random_partition(1000,5,seed=stream_seed(rec,'fold_partition','primary',sc,r))
            if r==0:
                import importlib
                law=L if which=='e' else l.law
                f=law.draw(sc,1000,replicate_seed(rec,sc,r)); assert (f.S==s).all()
            m=np.array([np.bincount(s[t],minlength=3) for _,t in j]).min(0); lo=np.minimum(lo,m)
            for a,rule in enumerate(('plan','pooled')):
                bad=[not (ok(float(m[k]),5,w[s==k].max()/w[s==k].min()) if a==0 else alt(w[s==k],m[k],5)) for k in range(3)]
                tot[a]+=np.array(bad+[any(bad)])
        print(rec.slug,sc,'hidden of 2000 (S0,S1,S2,marginal): plan',tot[0],'pooled-moment',tot[1],'fewest rows',lo,flush=True)
else:
    from tests.studies import fold_targeted_cvtmle as f, canonical_cvtmle as c
    import pyarrow.parquet as pq
    d=pq.read_table('tests/canonical/zepid_cvtmle/replicates.parquet').to_pandas()
    print(d.groupby(['implementation','scenario','estimand'],observed=True).size().to_string())
    for sc in d.scenario.unique():
        n=1000;bad=0;ks=[]; B=d[d.scenario==sc].replicate.nunique()
        for r in range(B):
            z=c.draw_scenario(sc,n,r)[0] if hasattr(c,'draw_scenario') else None
            a=z.A.to_numpy(); b=False
            k=np.array([[(a[t]==q).sum() for _,t in random_partition(n,10,seed=0)] for q in (0,1)])
            for q in (0,1):
                kk=k[q].astype(float); g=(kk/100).mean()
                b|=kk.min()<8 or 1e4*((kk-1)/1e4).sum()<8649*g*g*(1/kk).sum()
            bad+=b; ks.append(k.min())
        print(sc,B,'hidden ATE',bad,'fewest arm rows in a fold',min(ks),flush=True)
