from base import *
z=d.copy()
z.loc[fold(0),"w"]=0
for t in ("ate","att","atc","par","ey_obs"):
    run(z,t=t,targeting_scheme="fold")
    run(z,t=t,targeting_scheme="fold",cv_evaluation=True)
z.loc[fold(0),"w"]=np.where(a[fold(0)],1e-300,1)
for t in ("att","atc"):
    run(z,t=t,targeting_scheme="fold")
z=d.copy()
z.loc[fold(0),"y"]=np.nan
z.loc[1:10,"y"]=np.nan
run(z,targeting_scheme="fold",cv_evaluation=True)
z=d.copy()
z.loc[fold(int(np.random.SeedSequence(0).generate_state(2)[1])%(2**31-1)),"w"]=0
class Bomb(LinearRegression):
    def fit(self,*args,**kw):
        raise RuntimeError("learner ran")
for learner in (Bomb(),LinearRegression()):
    run(z,CTMLE,repeats=2,selection_folds=5,outcome_learner=learner)
