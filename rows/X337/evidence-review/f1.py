from common import *
from cleverly.estimators import TMLE
def witness(m=1000):
    rows=[]
    for c in range(m):
        w=c%2; nt=18 if w else 2; s=1e-5 if (c//2)%2 else -1e-5
        for a,k in ((1,nt),(0,20-nt)):
            y=np.zeros(k) if not w else np.where(np.arange(k)%2,.4,.6)+s
            for v in y: rows.append((c,w,a,v))
    return pd.DataFrame(rows,columns=["id","w","a","y"])
d=witness()
q=Known(lambda x:.5*x[:,1])
for alpha in ([None,1-1e-9] ):
    kw={} if alpha is None else {"alpha":alpha}
    r=TMLE(outcome_learner=q,treatment_learner=half(),q_bounds=(0,1),n_folds=2,random_state=0,estimands=["ate","ey"],**kw).fit(d,outcome="y",treatment="a",covariates=["w"],id="id").single()
    show(f"witness alpha={alpha}",r); info(r); label(r)
