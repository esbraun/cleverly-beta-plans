"""Package fits: which intervals does the fit show? Args: law n draws offset known(0/1) lower|auto."""
import sys, collections, time, numpy as np
import regimen_copy as R, run_copy as C, package_prototype as P
L=R.L
law,n,m,off,known,low=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
R.set_law(**C.LAWS[law]); c=collections.Counter(); t=time.time(); share=[]
for i in range(off,off+m):
    x=L.draw(n,i); extra={}
    if known:
        l2=np.nan_to_num(x.L2); a=x.A1
        extra=dict(treatment_probabilities=np.c_[L.g1(x.W1,x.W2),L.g2(l2,a)],censoring_probabilities=np.c_[L.c1(x.W1),L.c2(l2)])
    try:
        r=P.LTMLE(P.LearnedRegimen(),n_folds=10,random_state=i,outcome_learner=L.outcome_learner(),pseudo_learner=L.declared_node1(),
          treatment_learner=L.nuisance_learner(),censoring_learner=L.nuisance_learner(),**({} if low=="auto" else dict(g_bounds=(float(low),1)))).fit(x,**L.COLUMNS,**extra)
        e=r.estimates[L.ESTIMAND]; c[e.inference]+=1; b=r.config.g_bounds
    except Exception as err: c[type(err).__name__+": "+str(err)[:90]]+=1; b=None
print(sys.argv[1:],b,dict(c),(time.time()-t)/m)
