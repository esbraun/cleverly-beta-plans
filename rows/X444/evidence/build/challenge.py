"""Does the follower count bring a mixed plan to the coverage a fixed plan has today? And a drawn visit that never draws an arm.

24 clusters of 30, shared effect. Site-level first visit. python parity.py <seed> <samples>
Each interval is also read with the critical value of K - 2 followers.
"""
import sys, warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.stats import t as T
from cleverly.interventions import Incremental, Stochastic
from cleverly.learners import GLM
from cleverly.longitudinal import LTMLE, DynamicRegimen
X=lambda v:1/(1+np.exp(-v)); S=.7
U=np.random.default_rng(74386921).normal(0,S,200000)
def draw(r,arms,size=30):
    J=len(arms); g=np.repeat(np.arange(J),size); u=r.normal(0,S,J)[g]; w=r.integers(0,2,len(g)); a=np.asarray(arms)[g]
    l=r.binomial(1,X(-.3+.6*(a==1)+.3*w)); b=r.binomial(1,X(-.4+.8*l)); y=r.binomial(1,X(-.8+.5*(a==1)+.5*l+.7*b+u))
    return pd.DataFrame(dict(W=w,A=a,L=l,B=b,Y=y,g=g))
def truth(pa,qb):
    t=0
    for a,p in pa.items():
        for w in (0,1):
            for l in (0,1):
                pl=X(-.3+.6*(a==1)+.3*w); q=qb(X(-.4+.8*l))
                for b in (0,1): t+=p*.5*(pl if l else 1-pl)*(q if b else 1-q)*X(-.8+.5*(a==1)+.5*l+.7*b+U).mean()
    return t
half=Stochastic(lambda h:np.tile([.5,.5],(len(h),1)),"half",density_kind="known")
gap=Stochastic(lambda h:np.tile([.5,0.,.5],(len(h),1)),"gap",density_kind="known")
roles=dict(outcome="Y",treatment=["A","B"],baseline=["W"],time_varying=[[],["L"]],id="g")
base=dict(random_state=1,simultaneous=False,n_folds=1,treatment_learner=GLM(),outcome_learner=GLM(),pseudo_learner=GLM())
two=[1]*8+[0]*16; three=[0]*4+[2]*4+[1]*16
cases={"fixed (1,1)":(two,(1,1),{1:1.},lambda p:1.),"mixed (1,half)":(two,(1,half),{1:1.},lambda p:.5),"gap (gap,half)":(three,(gap,half),{0:.5,2:.5},lambda p:.5),"gap then fixed (gap,1)":(three,(gap,1),{0:.5,2:.5},lambda p:1.)}
if __name__=="__main__":
    seed,n=map(int,sys.argv[1:]); 
    for name,(arms,rule,pa,qb) in cases.items():
        if not name.startswith("gap ("): continue
        tr=truth(pa,qb); out=[]
        for i in range(n):
            d=draw(np.random.default_rng([0x4441,seed,i]),arms)
            e=LTMLE({"p":DynamicRegimen("p",rule)},**base).fit(d,**roles).estimates["ey_regimen[p]"]
            lo,hi=e.plugin_interval; z=T.ppf(.975,e.reference_df); k=T.ppf(.975,6)/z
            out.append((e.psi,e.std_error,e.reference_df,lo<=tr<=hi,abs(e.psi-tr)<=T.ppf(.975,6)*e.std_error,abs(e.psi-tr)<=T.ppf(.975,22)*e.std_error))
        o=np.array(out,float); print(name,"|n",n,"truth %.4f mean %.4f SD %.4f SE %.4f df %.1f"%(tr,o[:,0].mean(),o[:,0].std(ddof=1),o[:,1].mean(),np.median(o[:,2])),"| covered now",int(o[:,3].sum()),"wald df6",int(o[:,4].sum()),"wald df22",int(o[:,5].sum()),flush=True)
