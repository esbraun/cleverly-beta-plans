"""Check public losses directly against the library's unprojected contrast rule."""
from run import ev, np, msm, warnings, sys, json, influence_row, time
import cleverly.longitudinal.estimator as E
from cleverly.longitudinal._omission import with_omission_errors
sys.argv=["x",".","-","ltmle","auto","-.9","4000","1"]
a={}
exec((ev/"plans.py").read_text().split("def one(s)")[0],a)
log=ev.parent/"probes/public.ndjson"
seen={i["s"] for i in map(json.loads,log.open())} if log.exists() else set()
for s in range(120):
    if s in seen:continue
    start=time.process_time()
    d,_=a["law"](4000,np.random.default_rng([338,9,s]))
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        f=a["LTMLE"](a["P"],reference=None,msm=a["M"]["dummy"],n_folds=1,g_bounds="auto",simultaneous=False,random_state=1,
            **{k+"_learner":a["GLM"]() for k in ("outcome","pseudo","treatment")}).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]])
    draw=f.repeats[0]
    m=draw.msm_fits[0]
    c=with_omission_errors(f.data,{p.regimen.label:p for p in m.fits},draw.replay_recipe.plans,draw.mechanism,f.config.g_bounds)
    vals=msm(f,"auto",{k[12:-1]:None for k in f.estimates})
    out=dict(s=s,b=f.config.g_bounds,warn=sorted(set(i.category.__name__ for i in w)),terms={})
    for j,(k,e) in enumerate(f.estimates.items()):
        t=k[12:-1]
        v=vals[t]
        D=m.influence_curves[:,j]
        if t in ("first","second","always"):
            om=E._omission(f.data,f.scaler,"auto",D,c[t],c["never"])
            np.testing.assert_allclose([om.bound_ratio,om.omission_reach],[v["R"],v["H"]],atol=1e-12)
            admit=[E._admits_small(c[p]) for p in (t,"never")]
            for mode in ("fixed","auto"):
                z=E._truncation_status(e.inference,D,om,admit,truncation=mode,name=k,cluster=None)
                if e.supplies_inference:assert (z=="truncated_cumulative_plugin")==bool(v["hold"] or mode=="auto" and v["T2"])
                v[mode]=z
            v["minimum"]=min(np.min(c[p].cumulative[:,n.time-1][n.trained_on]) for p in (t,"never") for n in c[p].scored_nodes)
        v.update(shown=e.supplies_inference,ci=e.ci if e.supplies_inference else None,rse=influence_row(k,D).variance_rel_sd)
        out["terms"][t]=v
    out["sec"]=time.process_time()-start
    with log.open("a",newline="\n") as h:print(json.dumps(out,default=float),file=h)
    if s==2: print(out["terms"]["always"],flush=True)
