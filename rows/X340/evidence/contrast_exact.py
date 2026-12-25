# law F, plan means without msm: python ate.py BOUND A0 SHIFT N REPS
import sys; A=sys.argv[1:]; sys.argv=["x",*A,"dose"]
exec(open("/home/user/cleverly-beta-plans/rows/X338/evidence/four.py").read().split("def one(s)")[0])
def one(s):
    warnings.simplefilter("ignore"); d=E.law(E.n,np.random.default_rng([79,s]))
    f=E.LTMLE({"never":(0,0),"always":(1,1)},reference="never",g_bounds=(float(E.bound),1.),n_folds=1,outcome_learner=E.C(),pseudo_learner=E.R(),treatment_learner=E.C(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["S","W"],time_varying=[[],["L2"]])
    return [dict(k=k,psi=e.psi,lo=e.plugin_interval[0],hi=e.plugin_interval[1],se=e.plugin_std_error,st=e.inference) for k,e in f.estimates.items()]
if __name__=="__main__":
    with E.ProcessPoolExecutor(4) as ex: D=pd.DataFrame([a for z in ex.map(one,range(E.reps),chunksize=5) for a in z])
    print(A)
    for k,g in D.groupby("k"):
        t=mu["always"]-mu["never"] if k.startswith("ate") else mu["always" if "always" in k else "never"]
        c=lambda q:f"{((q.lo<=t)&(q.hi>=t)).mean():.3f}({len(q)})" if len(q) else "none"
        w=g.st=="truncated_cumulative_plugin"
        print(k,"cov",c(g),f"SE/SD {np.sqrt((g.se**2).mean())/g.psi.std():.3f} withheld {w.mean():.3f} kept",c(g[~w]))
