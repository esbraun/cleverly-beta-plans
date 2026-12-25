import sys,time,warnings; warnings.filterwarnings("ignore")
from harness.data import discrete_survival
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LongitudinalData, SurvivalCTMLE
n,p,hs=int(sys.argv[1]),int(sys.argv[2]),[int(h) for h in sys.argv[3].split(",")]
f,t=discrete_survival(n,p,categorical="codes",n_truth=2000); d=t.design
data=LongitudinalData.from_time_to_event(f,time=d["time"],event=d["event"],treatment=d["treatment"],baseline=list(d["baseline"]),grid=tuple(range(1,int(f["T"].max())+1)))
b=time.time(); r=SurvivalCTMLE({"a1":1,"a0":0},reference="a0",horizons=hs,outcome_learner=LogisticRegression(max_iter=1000),hazard_pooling="pooled",random_state=0).fit(data)
print(n,p,len(data.baseline_names),hs,"%.0f s"%(time.time()-b),{k:sum(v.target_solves) for k,v in r.selection.items()},sum(sum(v.target_solves) for v in r.selection.values()),flush=True)
