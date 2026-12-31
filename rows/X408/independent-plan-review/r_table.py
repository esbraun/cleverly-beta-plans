"""Rev 2, limit 3 and B2 on incidence_total(): rows whose availability moves although their own status does not. Seed 408999: r_table.py method start stop.
main rule: E:3956, NaN when the table is mixed and the row's status is not the fit's. fixed rule: supplies_inference(row status), as rev 2 section 3 asks."""
from amend import *
import ast
from cleverly._inference_status import supplies_inference as sup
src=open("/tmp/evidence/final_library.py").read()
exec(ast.unparse(next(x for x in ast.parse(src).body if isinstance(x,ast.FunctionDef) and x.name=="draw")))
method=sys.argv[1]; np.random.seed(88002); c=np.zeros(4,int); hit=[]
def main_rule(S,fit): m=sup(fit) and any(not sup(s) for s in S); return [not(m and s!=fit) and sup(fit) for s in S]
def fixed(S,fit): return [sup(s) for s in S]
for i in range(int(sys.argv[2]),int(sys.argv[3])):
    df,K,cs,static,wt,_=draw(np.random.default_rng([408999,i]))
    a=dict(reference="ctl",horizons=list(range(1,K+1)),n_folds=1,treatment_learner=LogisticRegression(random_state=88004),outcome_learner=T2().set_params(random_state=88003),random_state=88005)
    a.update(dict(survival_model=method) if method=="hazard" else dict(pseudo_learner=LinearRegression()))
    r=LTMLE({"one":1,"ctl":0} if static else REG,**a).fit(df,outcome={x:[f"{x}{k+1}" for k in range(K)] for x in cs},treatment="A",baseline=["W"],weights="wt")
    def st():
        t=r.incidence_total(); return list(t["inference"]) if "inference" in t else [r.inference_status]*len(t), list(np.isfinite(t["std_err"])) if "std_err" in t else [False]*len(t)
    with proto.setting("off"): S0,seen0=st()
    S1,_=st(); f=r.inference_status; assert seen0==main_rule(S0,f),(S0,seen0)
    same=[x==y for x,y in zip(S0,S1)]
    bad=lambda u,v:any(p!=q for p,q,k in zip(u,v,same) if k)
    z=(bad(main_rule(S0,f),fixed(S1,f)),bad(main_rule(S0,f),main_rule(S1,f)),bad(fixed(S0,f),fixed(S1,f)))
    c+=[1,*z]
    if any(z): hit.append(i)
print(method,"samples",c[0],"| a kept row moves: main against rev 2's build",c[1],"| if the build keeps main's test",c[2],"| if both sides have the fixed test",c[3],hit,flush=True)
