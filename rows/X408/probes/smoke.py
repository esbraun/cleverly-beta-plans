"""Development only, no final seed. Exercise both fits plus functions. Time closed form separately."""
from time import process_time,perf_counter
import proto
from repro import *
import pilot,ast
warnings.filterwarnings("ignore")
src=Path(__file__).resolve().parents[1]/"evidence"/"final_library.py"
tree=ast.parse(src.read_text())
exec(compile(ast.Module([node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=="draw"],[]),str(src),"exec"))
fs=next(n.value for n in ast.walk(tree) if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=="fs")
funcs=eval(compile(ast.Expression(fs),str(src),"eval"))
np.random.seed(88002)
for m in ("iterated_mean","hazard"):
    for i in [26,*range(8)]:
        t=process_time()
        d,K,cs,static,wt,f=draw(np.random.default_rng([770401 if i==26 else 408017,i]))
        lab="one" if static else "rule"
        opt=dict(reference="ctl",horizons=list(range(1,K+1)),n_folds=1,treatment_learner=LogisticRegression(random_state=88004),outcome_learner=T2().set_params(random_state=88003),random_state=88005)
        opt.update(dict(survival_model=m) if m=="hazard" else dict(pseudo_learner=LinearRegression()))
        def run(o):
            return LTMLE({"one":1,"ctl":0} if static else REG,**opt).fit(d,outcome=o,treatment="A",baseline=["W"],weights="wt")
        r=run({c:[f"{c}{k+1}" for k in range(K)] for c in cs})
        a=run([f"E{k+1}" for k in range(K)])
        H=[k for k in r.estimates if k.startswith("cif")]
        N=[f"cif_regimen[{lab}, {c} @ t={K}]" for c in cs]
        D=[f"ate_regimen[{lab} vs ctl, {c} @ t={K}]" for c in cs]
        keep=f&(d.wt>0)
        full=(d.loc[keep,f"E{K}"]==1).all()
        seen=[n for n,c in zip(N,cs) if d.loc[keep,f"{c}{K}"].any()]
        def check():
            y=[r.contrast(h,H) for h in funcs]
            y+=[r.contrast(lambda x:x.sum(),N,scale="level"),r.contrast(lambda x:x.sum(),D),r.contrast(lambda x:1-x.sum(),N,scale="level"),r.contrast(lambda x:x[0]-x[1],N[:2]),r.contrast(lambda x:np.log(x.sum()),N),r.rmst(lab,K+1),r.rmst(lab,K+1,versus="ctl")]
            if K>1:y.append(r.contrast(lambda x:x[:len(cs)].sum()-x[len(cs):].sum(),N+[v.replace(f"t={K}",f"t={K-1}") for v in N]))
            if len(seen)>1:y.append(r.contrast(lambda x:x.sum(),seen,scale="level"))
            r.incidence_total()
            return y
        with proto.setting("off"): off=check()
        on=check()
        assert all(x.psi==y.psi and x.variance==y.variance and x.influence_curve.tobytes()==y.influence_curve.tobytes() for x,y in zip(off,on))
        assert not full or not on[4].supplies_inference
        anyvals=[a.estimates[f"risk_regimen[{lab} @ t={K}]"],a.estimates[f"ate_regimen[{lab} vs ctl @ t={K}]"],a.rmst(lab,K+1),a.rmst(lab,K+1,versus="ctl")]
        print(m,i,len(d),K,full,on[1].psi,"any",sum(e.supplies_inference for e in anyvals),process_time()-t,flush=True)
for n in [100,600,2000]:
    g=np.random.default_rng([408018,n])
    t=process_time()
    for j in range(100):
        while not pilot.one(g,n,.7,3/(.15*n),.1): pass
    print(n,process_time()-t,flush=True)
