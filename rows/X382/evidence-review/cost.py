"""Working models on a bounded cost whose weighted followers under a all sit at the lower limit (LTMLE, SDR, IPSI builder)."""
import os,sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"simple.py")).read().split('M={"%s msm')[0])
from sklearn.tree import DecisionTreeRegressor
def run(on,f,d,k):
    switch(on,d.wt)
    try: return res(f,d,k)
    except Exception as e: return (type(e).__name__,str(e)[:80]),np.zeros(0)
C=Counter();mx=0
for i in range(20):
    r=np.random.default_rng(i);n=400
    W,A=r.integers(0,2,(2,n));wt=(r.random(n)>=.2)*1.
    y=np.where(A==1,0.,r.gamma(2.,1.,n)); y[(A==1)&(wt==0)]=2.
    d=pd.DataFrame(dict(W=W,A=A,wt=wt,Y=y)); k=dict(outcome="Y",treatment=["A"],baseline=["W"],weights="wt")
    for ln,q in(("OLS",OLS()),("tree",DecisionTreeRegressor(max_depth=2,random_state=0))):
        for c in(LTMLE,SDR):
            for f in(1,4):
                g=lambda:c(ab,msm=msm(),simultaneous=False,n_folds=f,outcome_learner=q,treatment_learner=LR(),random_state=0)
                a,b=run(False,g,d,k),run(True,g,d,k)
                key=(c.__name__,ln,f)
                if not len(a[1]) or not len(b[1]): C[key+(str(a[0])[:60],str(b[0])[:60])]+=1; continue
                mx=max(mx,max(abs(x[1]-z[1]) for x,z in zip(a[0],b[0])))
                C[key+("same status",[x[2] for x in a[0]]==[x[2] for x in b[0]])]+=1
for k,v in C.items(): print(k,v)
print("max coefficient shift",mx)
