"""Rehearsal of Part B on current main, development seed 408999: r_dev.py method start stop. Errors, nonfinite numbers, B3 and B4 as declared."""
import proto,ast,sys,os
from repro import *
src=[p for p in ("/home/user/cleverly-beta-plans/rows/X408/evidence/final_library.py",)][0]
tree=ast.parse(open(src).read()); exec(compile(ast.Module([x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="draw"],[]),src,"exec"))
m,a0,b0=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); np.random.seed(88002)
c=dict(n=0,full=0,static_full=0,err=0,nonfinite=0,B3_T_kept=0,B4_kept=0,any_err=0,dT_kept_full=0,unconv=0); notes=[]
for i in range(a0,b0):
    d,K,cs,static,wt,f=draw(np.random.default_rng([408999,i])); lab="one" if static else "rule"
    keep=f&(d.wt>0); last=keep&((d[f"E{K-1}"]==0) if K>1 else True); full=bool(last.any() and (d.loc[last,f"E{K}"]==1).all())
    o=dict(reference="ctl",horizons=list(range(1,K+1)),n_folds=1,treatment_learner=LogisticRegression(random_state=88004),outcome_learner=T2().set_params(random_state=88003),random_state=88005)
    o.update(dict(survival_model=m) if m=="hazard" else dict(pseudo_learner=LinearRegression()))
    c["n"]+=1; c["full"]+=full; c["static_full"]+=full and static
    N=[f"cif_regimen[{lab}, {x} @ t={K}]" for x in cs]; D=[f"ate_regimen[{lab} vs ctl, {x} @ t={K}]" for x in cs]
    try:
        r=LTMLE({"one":1,"ctl":0} if static else REG,**o).fit(d,outcome={x:[f"{x}{k+1}" for k in range(K)] for x in cs},treatment="A",baseline=["W"],weights="wt")
        c["unconv"]+=not r.converged; q=list(r.estimates.values())
        T=r.contrast(lambda x:x.sum(),N,scale="level"); dT=r.contrast(lambda x:x.sum(),D)
        q+=[T,dT,r.contrast(lambda x:np.log(x.sum()),N),r.contrast(lambda x:x[0]-x[1],N[:2]),r.rmst(lab,K+1),r.rmst(lab,K+1,versus="ctl")]; r.incidence_total()
        if full: c["B3_T_kept"]+=T.supplies_inference; c["dT_kept_full"]+=dT.supplies_inference
        bad=[e for e in q if not(np.isfinite(e.psi) and np.isfinite(e.plugin_std_error))]; c["nonfinite"]+=bool(bad)
        if bad: notes.append((i,"nonfinite",len(bad)))
    except Exception as x: c["err"]+=1; notes.append((i,static,full,type(x).__name__,str(x)[:110]))
    try:
        y=LTMLE({"one":1,"ctl":0} if static else REG,**o).fit(d,outcome=[f"E{k+1}" for k in range(K)],treatment="A",baseline=["W"],weights="wt")
        if full: c["B4_kept"]+=any(e.supplies_inference for e in (y.estimates[f"risk_regimen[{lab} @ t={K}]"],y.estimates[f"ate_regimen[{lab} vs ctl @ t={K}]"],y.rmst(lab,K+1),y.rmst(lab,K+1,versus="ctl")))
    except Exception as x: c["any_err"]+=1; notes.append((i,static,full,"any",type(x).__name__,str(x)[:110]))
print(m,c,notes[:8],flush=True)
