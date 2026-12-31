"""Seeded end-to-end screens. One process. Each file resumes on the next draw."""
from pathlib import Path
import sys,warnings
warnings.filterwarnings('ignore')
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier,DummyRegressor
from cleverly.estimators import TMLE
from cleverly.interventions import Rule,Static,Stochastic
from cleverly.longitudinal import LTMLE,DynamicRegimen
from tests.unit.test_fold_average_record import _alternate,KEEP,ZERO
from prototype import install,seen,constant
install()
root=Path(__file__).parent
routes=['rule','shared','three','fold','weighted','longfold','two','visits']
def draw(route,thin,i):
    seen.clear()
    rng=np.random.default_rng(3851231+i+100000*thin)
    p=(.006 if rng.random()<.5 else .06) if thin else .32
    l=3 if route=='three' else 2
    k={'two':2,'visits':3}.get(route,1)
    n=2400 if k>1 else l*600
    j=np.arange(n)
    s=j//(l**k)%2
    a=j%l
    y=rng.binomial(1,p,n)
    d=pd.DataFrame(dict(S=s,A=a,Y=y,w=1+(j//4%3)*(.25 if route=='weighted' else 0.)))
    opts=dict(random_state=17,simultaneous=False,outcome_learner=DummyClassifier(),treatment_learner=DummyClassifier())
    fold=route in ('fold','weighted','longfold')
    if fold:
        policy=_alternate(KEEP,ZERO,KEEP,ZERO,KEEP)
    if k==1 and route!='longfold':
        if fold:
            est=TMLE(policies=[policy,ZERO],reference=ZERO.name,n_folds=5,**opts)
        else:
            rule=Rule(lambda h:np.asarray(h['S'])*(l-1),name="mix",rule_kind="known")
            def chance(h):
                z=np.asarray(h['S'])*.4
                return np.column_stack([1-z,z])
            other=Stochastic(chance,name='share',density_kind='known') if route=='shared' else Static(0)
            est=TMLE(interventions=[rule,other],cross_fit=False,**opts)
        result=est.fit(d,treatment="A",outcome="Y",covariates=["S"],weights="w").single()
    else:
        cols=['A']
        for m in range(1,k):
            cols.append('A'+str(m))
            d[cols[-1]]=j//2**m%2
        def plan(label,u):
            return DynamicRegimen(label,tuple(Stochastic(lambda h,v=v:np.tile([1-v,v],(len(h),1)),label+str(m),density_kind='known') for m,v in enumerate(u)),rule_kind='known')
        plans=([DynamicRegimen('alt',(policy,)),DynamicRegimen('zero',(ZERO,))] if fold else
               [plan('alt',[.75,.65,.7][:k]),plan('zero',[.25,.35,.3][:k])])
        result=LTMLE(plans,reference='zero',n_folds=5 if fold else 1,pseudo_learner=DummyRegressor(),**opts).fit(d,treatment=cols,outcome='Y',baseline=['S'],weights='w',mechanism_law='target',treatment_probabilities={col:{v:np.full(n,.5) for v in range(2)} for col in cols})
    e=next(x for x in result.estimates.values() if x.components and x.scale=='difference')
    # A proper hit differs from a whole-arm or whole-node loss. Never count
    # such a loss as rescued by the simplified fixture probe.
    whole=any(np.ptp(y[a==v])==0 for v in np.unique(a)) if k==1 and route!='longfold' else False
    hit=bool(seen) and not whole
    kept=e.supplies_inference and not whole
    if hit and kept:assert e.interval_scale=='skew_t' and e._hidden==e._added
    def rare(mask):
        v=y[mask]
        return min(v.sum(),len(v)-v.sum())
    counts=[rare(a==v) for v in np.unique(a)]
    if k>1:
        counts.extend(rare(d[col].to_numpy()==v) for col in cols for v in (0,1))
    if route in ['rule','shared','three']:
        counts.extend([rare((s==1)&(a==l-1)),rare((s==0)&(a==0)),rare((s==1)&(a==0))])
    if fold:
        pa,pb=[x._record for x in e.components]
        if pa is not None and pb is not None:
            gap=abs(pa._policy(0)-pb._policy(0)).max(axis=1)>1e-12
            for v in (0,1):
                counts.append(rare(gap&(pa.population.nodes[0].taken==v)) if np.array_equal(pa.population.rows,j) else min(np.sum(pa.population.outcome[gap&(pa.population.nodes[0].taken==v)]==z) for z in (0,1)))
    clean=kept and not hit and min(counts)>=10 and not e._flag
    cover=kept and e.ci[0]<=0<=e.ci[1]
    reason=('whole' if whole else e.inference if not kept else 'paid' if e._added else 'plain')
    return [i,p,int(hit),int(kept),int(clean),int(cover),reason,e.psi,e.std_error if kept else np.nan,e.interval_scale if kept else '-',int(len([x for x in result.estimates.values() if x.scale=='level' and x.inference in constant]))]
def run(route,thin,stop):
    path=root/f'{route}-{thin}.csv'
    start=len(path.read_text().splitlines())-1 if path.exists() else 0
    with path.open('a',newline='\n',encoding='utf8') as h:
        if not start and path.stat().st_size==0:print('i,p,hit,keep,clean,cover,reason,psi,se,scale,held',file=h)
        for i in range(start,stop):
            print(*draw(route,thin,i),file=h,sep=',',flush=True)
    print(route,thin,stop,flush=True)
if __name__=='__main__':
    for r in sys.argv[2:] or routes:
        for t in [0,1]: run(r,t,int(sys.argv[1]))
