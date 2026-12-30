"""A real delete-group refit, including an empty stratum in the second run."""
from check import *
from cleverly.data.replicates import ReplicateDesign,replicate_df
from cleverly.longitudinal import LongitudinalData
from cleverly.learners import GLM
for empty in (False,True):
    d=t.sample(7)
    # Group 0 owns every late a event. Split remaining units over 39 groups.
    event=(d.A==1)&(d.Y1==0)&(d.Y2==1)
    d.loc[event,"W"]=[0,1]
    d["group"]=np.where(event,0,1+np.arange(len(d))%39)
    d["st"]=d.group//2
    d.wt=np.where((d.st==19)&empty,0.,1.)
    cols=[]
    for j in range(38 if empty else 40):
        col=f"r{j}"
        cols.append(col)
        d[col]=d.wt*np.where(d.group==j,0,np.where(d.st==j//2,2,1))
    data=LongitudinalData.from_frame(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"],
        weights="wt",id="group",replicates=ReplicateDesign(columns=tuple(cols),type="JKn",strata="st"))
    print("design",empty,event.sum(),len(cols),replicate_df(data.replicates),flush=True)
    est=LTMLE({"a":1,"b":0},reference="b",random_state=0,n_folds=1,simultaneous=False,
              outcome_learner=GLM(family="binomial"),treatment_learner=GLM(family="binomial"),
              replicate_variance="refit",horizons=[2])
    orig=LTMLE.refit
    for active in (False,True):
        switch(d,active)
        seen=[]
        def wrapped(self,data,*args,**kw):
            t.current=seq.current=data.weights
            r=orig(self,data,*args,**kw)
            seen.append((int(sum(data.weights>0)),status(r)[0][1:3],next(iter(r.estimates.values())).psi))
            t.current=seq.current=d.wt.to_numpy()
            return r
        LTMLE.refit=wrapped
        r=est.fit(data)
        print(active,len(seen),seen[:2],status(r),flush=True)
    LTMLE.refit=orig
