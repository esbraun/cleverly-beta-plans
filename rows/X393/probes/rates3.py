from replay3 import *
from check3 import mark
from cleverly.interventions import FittedPolicy,ModifiedPolicy
from cleverly.longitudinal import DynamicRegimen
import time
from pathlib import Path
import json
known=ModifiedPolicy("one",apply=lambda a,h: np.ones(len(a)),policy_kind="known")
q=DynamicRegimen("q",(FittedPolicy("f",fit=lambda f:known,target="fold_average"),))
def policy(s):
    r=np.random.default_rng(s)
    i=np.arange(240)
    d=pd.DataFrame(dict(g=i//12,w=r.normal(size=len(i)),a=i%2,
        y=r.binomial(1,np.where(i%2,.10,.32))))
    data=LongitudinalData.from_frame(d,baseline=["w"],treatment=["a"],outcome="y",id="g")
    return LTMLE([q],n_folds=5,random_state=0,simultaneous=False,
        treatment_learner=LogisticRegression(),outcome_learner=LinearRegression(),
        node_bounds={1:(.03,1.)},cluster_variance="jackknife"),data
def row(tag,s):
    t=time.process_time()
    x,refs,ws=run(*(policy(s) if tag=="policy" else case(s,tag=="hazard",tag!="default",.10 if tag!="common" else .32)))
    hits=[i for i,z in enumerate(refs) if mark(z)]
    later=[i for i in hits for f in refs[i].fits.values() for step in f.steps
        if (u:=step.fluctuation) and u.folds and not u.converged and u.failure is None and u.folds[0].converged]
    e=list(x.estimates.values())[0 if tag in ("policy","hazard") else 1]
    return [tag,s,bool(x.converged),len(ws),len(refs),hits,later,bool(e.supplies_inference),round(time.process_time()-t,4)]
out=Path(__file__).with_suffix(".txt")
rows=[json.loads(line) for line in out.read_text().splitlines()] if out.exists() else []
for tag,n in [("policy",3),("default",12),("common",12),("rare",24),("hazard",24)]:
    for s in range(39310,39310+n):
        if any(r[:2]==[tag,s] for r in rows): continue
        v=row(tag,s)
        with out.open("a",newline="\n") as f: print(json.dumps(v),file=f)
        rows.append(v)
    a=[r for r in rows if r[0]==tag]
    print(tag,len(a),"hit, converged hit, previously quiet hit, later fold, shown hit, CPU s",
          sum(bool(r[5]) for r in a),sum(r[2] and bool(r[5]) for r in a),
          sum(not r[3] and bool(r[5]) for r in a),sum(len(r[6]) for r in a),
          sum(r[7] and bool(r[5]) for r in a),round(sum(r[8] for r in a),3),flush=True)
