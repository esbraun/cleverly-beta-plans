from base import *
from sklearn.linear_model import Ridge
from cleverly.learners.crossfit import Folds
lab=random_partition(n,5,seed=0).assignment
z=d.assign(w=r.uniform(.5,2,n)*(lab>0))
for j,p in ((0,100),(1,100),(1,80)):
    keep=lab>=j
    e=TMLE(estimands=("ate",),n_folds=5-j,random_state=0,simultaneous=False,
           q_bounds=(0.,20.),g_bounds=(.05,.95),targeting_scheme="fold",
           outcome_learner=Ridge(alpha=p),treatment_learner=DummyClassifier())
    e._frozen_folds=(Folds(lab[keep]-j,5-j),)
    v=e.fit(z[keep].reset_index(drop=True),outcome="y",treatment="a",
            covariates=["x"],weights="w").single().estimates["ate"]
    print(j,p,round(v.psi,9),round(v.std_error,8))
for k in (20,30,50,80):
    print(k,sum(any(not np.any(j<k) for _,j in random_partition(n,10,seed=i))
                for i in range(2000)))
z=d.assign(w=np.where((lab==0)&(a==1),1e-300,1.))
for t in ("att","atc"): run(z,t=t,targeting_scheme="fold")
for t in ("att","atc"):
    zz=d.assign(a=np.arange(n)%3,w=np.where((lab==0)&(np.arange(n)%3==2),0.,1.))
    run(zz,t=t,targeting_scheme="fold")
    run(zz,t=t,cv_evaluation=True)
