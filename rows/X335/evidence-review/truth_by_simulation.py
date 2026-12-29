import sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, ".")  # run from a cleverly-tmle checkout
import numpy as np
from contextlib import ExitStack
from tests.diagnostics.x335_fold_covariance import run as R
name=sys.argv[1]; M=int(4e6)
with ExitStack() as st:
    law=R.configure(name,st); fr,res=R.fit(name,law,11,12,13); h=law.harness(res,fr,"declared")
    a=np.asarray(res.folds.assignment); V=res.folds.n_folds; two=R.two
    # value of the fold rules: refit Q-learning by hand (sklearn), simulate the law under them
    from cleverly.longitudinal import learned as lr, LearnedRegimen
    vals=[];rng=np.random.default_rng(5)
    if law is two:
        from sklearn.base import clone
        for v in range(V):
            tr=a!=v; f=fr; ok=tr&(f.Y.notna().to_numpy()); X2=f[["W1","W2","L2"]].to_numpy(); X1=f[["W1","W2"]].to_numpy(); A1=f.A1.to_numpy();A2=f.A2.to_numpy()
            q={(i,j):clone(two.outcome_learner()).fit(X2[ok&(A1==i)&(A2==j)],f.Y.to_numpy()[ok&(A1==i)&(A2==j)]) for i in (0,1) for j in (0,1)}
            q1={}
            for i in (0,1):
                m=tr&(f.C1==1).to_numpy()&(A1==i); c=np.maximum(q[i,0].predict_proba(X2[m])[:,1],q[i,1].predict_proba(X2[m])[:,1]); q1[i]=clone(two.NODE1_LEARNERS["declared"]()).fit(X1[m],c)
            w1=rng.uniform(-1,1,M//V*5);w2=rng.binomial(1,.5,w1.size).astype(float);X=np.column_stack([w1,w2])
            d1=(np.clip(q1[1].predict(X),0,1)>np.clip(q1[0].predict(X),0,1)).astype(float)
            l2=two.l2_mean(d1,w1,w2)+rng.standard_normal(w1.size); XX=np.column_stack([w1,w2,l2])
            p={k:m.predict_proba(XX)[:,1] for k,m in q.items()}
            d2=np.where(d1==1,p[1,1]>p[1,0],p[0,1]>p[0,0]).astype(float)
            z=two.qbar0(d1,d2,l2,w1,w2); vals.append((np.mean(a==v),z.mean(),z.std()/np.sqrt(z.size)))
        mc=sum(w*m for w,m,_ in vals); se=np.sqrt(sum((w*s)**2 for w,_,s in vals)); print(name,"harness",h.truth,"MC",mc,"mc se",se,"fit se",res[law.ESTIMAND].plugin_std_error,"oracle_se",h.oracle_se,flush=True)
    else: print(name,h.truth,res[law.ESTIMAND].plugin_std_error,h.oracle_se)
