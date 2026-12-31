"""Every estimate of the route battery with the mark off, dumped for a comparison of base and build."""
import sys, json, hashlib, dataclasses
src=open("routes.py").read(); src2=open("routes2.py").read()
head=src[:src.index("def look(")]; exec(head)
rec={}
HAS="_static_rr" in {f.name for f in dataclasses.fields(__import__("cleverly.inference",fromlist=["x"]).ParameterEstimate)}
def dump(tag,k,e):
    on = HAS and e.reads_skew_t and e._static_rr
    o = replace(e,_static_rr=False) if HAS else e
    v=[o.psi,o.variance,o.plugin_std_error,*o.plugin_interval,o.effective_df or -1,o._plugin_pvalue()]
    rec[f"{tag}|{k}"]=[bool(on),o.interval_scale,o.inference,e.support.label,str(e.support.row),hashlib.sha256(np.asarray(v,float).tobytes()+o.influence_curve.tobytes()).hexdigest()]
def look(tag,r):
    for k,e in r.estimates.items(): dump(tag,k,e)
    for kind in ("rr","or"):
        for a,b in (("ey[1]","ey[0]"),("ey[0]","ey[1]")):
            try: dump(tag,f"ratio {kind} {a}",r.ratio(a,b,kind=kind))
            except Exception as x: rec[f"{tag}|ratio {kind} {a}"]=[False,type(x).__name__,str(x)[:80]]
def run(tag, cls=TMLE, data=d, fit={}, cov=("W",), **k):
    k = dict(dict(outcome_learner=L(), treatment_learner=L(), estimands=("ey","rr","or","ate"), random_state=1, n_folds=5, simultaneous=False), **{x:y for x,y in k.items() if x!="estimands"})
    try: r = cls(**k).fit(data, outcome="Y", treatment="A", covariates=list(cov), **fit).single()
    except Exception as x: rec[tag]=[False,type(x).__name__, str(x)[:100]]; return
    look(tag,r)
exec(src[src.index('run("plain")'):]); exec(src2[src2.index('\nm = d.copy()'):])
o=d.copy(); o["A"]=rng.binomial(1,.4,n); o["Y"]=rng.binomial(1,.2+.2*o.A).astype(float); run("ordinary",data=o); run("ordinary repeats",data=o,repeats=3)
json.dump(rec,open(sys.argv[1],"w"),indent=1); print(len(rec))
