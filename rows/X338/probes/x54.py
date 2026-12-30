"""Local S-l3 configuration screen. Same property seed and law as the study."""
from run import ev,np,msm,json
import csv
from tests.studies import few_cluster_longitudinal_msm as M, few_cluster_longitudinal_looks as looks
from cleverly.exceptions import CleverlyError
D=M.designs
path=ev.parents[1]/"X54/diag"
selected={}
for phase in ("l3-rerun","l3-rerun2"):
    for row in csv.DictReader((path/phase/"timing.csv").open()):
        if float(row["share"])>0 and row["g_bounds"]=="auto":
            key=(row["design"],row["sizes"],row["fit"])
            selected[key]=min(int(row["clusters"]),selected.get(key,100))
log=ev.parent/"probes/x54.ndjson"
seen={tuple(i["key"]) for i in map(json.loads,log.open())} if log.exists() else set()
for name,sizes,fit in sorted(selected,reverse=True):
    j=selected[name,sizes,fit]
    key=(name,sizes,j,fit)
    if key in seen:continue
    seed=D.draw_seed(name,sizes,j,0,looks.stream_of(key[:3]),M.S_L3.seed)
    law=M.law.DESIGNS_BY_NAME[name]
    d=M.law.draw(law,j,D.STEP_LAWS.get(sizes,sizes),seed,latent="step" if sizes in D.STEP_LAWS else "scaled")
    result=dict(key=key)
    try:
        f=M.fit_draw(fit,law,j,d)
    except CleverlyError as ex:
        result["error"]=type(ex).__name__
    else:
        m=f.msm_fits
        result.update(terms=len(f.estimates),shown=sum(e.supplies_inference for e in f.estimates.values()),
                      clipped=any(x.omitted_curve_scaled is not None for u in m for x in u.fits),
                      floor=any(f._max_truncated(x)[0]>.05 for u in m for x in u.fits))
        assert f.config.g_bounds[0]==.01
        if result["clipped"]:
            lost=[]
            for u in m:
                from dataclasses import replace
                g=replace(f,repeats=(replace(f.repeats[0],msm_fits=(u,)),),estimates={k:e for k,e in f.estimates.items() if u.cause is None or k.endswith(", "+str(u.cause)+"]")})
                assert len(g.estimates)==len(u.model.terms)
                v=msm(g,"auto",{k[12:-1]:0 for k in g.estimates})
                for k,r in v.items():
                    if r["hold"]: lost.append([k,r["R"],r["H"],r["status"]])
            result["trigger"]=lost
    with log.open("a",newline="\n") as h:print(json.dumps(result,default=float),file=h)
    if result.get("trigger") or result.get("floor"): print(result,flush=True)
