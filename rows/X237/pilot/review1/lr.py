import sys; sys.path.insert(0,"/tmp/x237-review")
from s import *
from cleverly.learners.parametric import ParametricOutcome
from cleverly.interventions import LearnedRule
rngM=np.random.default_rng(1)
def one(arg):
    n,p,i=arg; rng=np.random.default_rng([97,p,i]); x=rng.normal(size=(n,p)); a=rng.binomial(1,.5,n)
    pr=lambda A,w: expit(-.3+.3*w+A*(.1+.4*w))
    y=(rng.random(n)<pr(a,x[:,0])).astype(int)
    f=pd.DataFrame(x,columns=[f"W{j}" for j in range(p)]); cov=list(f); f["A"]=a; f["Y"]=y
    q=ParametricOutcome(features="arm_interactions").fit(np.column_stack([a,x]),y); c=np.asarray(q.coef_).ravel() if hasattr(q,"coef_") else np.array(q.diagnostics_.coef)
    c=np.array(q.diagnostics_.coef); b0=c[1]; b=c[2+p:]
    s=np.linalg.norm(b[1:]); z=np.random.default_rng([7,i]).normal(size=(40000,2)); d=b0+b[0]*z[:,0]+s*z[:,1]>0
    t=np.where(d,pr(1,z[:,0]),pr(0,z[:,0])).mean()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r=TMLE(outcome_learner=ParametricOutcome(features="arm_interactions"),treatment_learner=GLM(),learned_rule=LearnedRule(),random_state=i,simultaneous=False,cross_fit=False,n_jobs=1).fit(f,outcome="Y",treatment="A",covariates=cov).single()
        k=[u for u in r.estimates if "rule" in u][0]; e=r.estimates[k]
    return dict(err=e.psi-t,se=e.std_error,hit=e.ci[0]<=t<=e.ci[1],lab=e.support.label,row=e.support.row,k=k)
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex:
        for n,p in((2000,2),(2000,19)):
            g=pd.DataFrame(ex.map(one,[(n,p,i) for i in range(1000)],chunksize=4))
            print(n,p,"cols",2*p+1,"ratio",(2*p+1)/n,"cover",g.hit.mean(),"SE/SD",round(np.sqrt((g.se**2).mean())/g.err.std(),3),"bias/SD",round(g.err.mean()/g.err.std(),2),"supported",(g.lab=="supported").mean(),g.row.iloc[0],g.k.iloc[0],flush=True)
