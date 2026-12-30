"""Test the solver's own acceptance at an exact balanced JK1 root."""
from oracle import run, settled, scores, one, se, np, time
t = time.process_time()
for m in (24,):
    exact = np.sqrt(15)*4/(15*m)
    for rule in ("relative","scaled_var","sample_size"):
        for bounded in (False, True):
            opts = dict(step_bound=1e-5,max_iter=1) if bounded else {}
            x,c,w = run("R",39381,16,m,law="flat",stopping=rule,**opts)
            e = one(x)
            fs = [f for a in c for f in scores(a)]
            accepted = [f.relative_score_norm<=1e-10 if rule=="relative" else f.rule_ratio<=1 for f in fs]
            assert len(c)==16 and e.supplies_inference and settled(x)
            assert abs(e.std_error-se("R",x,c))<1e-12
            print(m,rule,bounded,"full",e.psi,"solved",sum(accepted),len(fs),
                  "children converged",sum(map(settled,c)),"max relative",max(f.relative_score_norm for f in fs),
                  "max ratio",max((f.rule_ratio or 0) for f in fs),"SE",e.std_error,"exact",exact,
                  "error",e.std_error/exact-1,"warnings",[v.category.__name__ for v in w],flush=True)
print("cpu seconds",time.process_time()-t)
