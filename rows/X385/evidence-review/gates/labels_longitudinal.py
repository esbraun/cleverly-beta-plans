"""Labels that X385's 281 entries read today: rule, stochastic and coefficient entries, at 20, 30 and 39 clusters of equal size, 2 mechanisms, one plan at a time beside the static ones."""
import sys,warnings,csv,collections; warnings.simplefilter("ignore")
sys.path.insert(0,"/tmp/w/x353/rows/X353/probes/floors")
from joblib import Parallel,delayed
from splice import S,STATIC,frame_of,law
from tests.studies import few_cluster_longitudinal_msm as M
E={(r["family"],r["design"],r["kind"]):int(r["shipped"]) for r in csv.DictReader(open("/tmp/w/x353/rows/X385/probes/rev4/entries.csv"))}
def read(family,name,J,mech,only):
    warnings.simplefilter("ignore"); d=law.DESIGNS_BY_NAME[name]
    drop=tuple(g.name for g in law.regimens(d) if g.kind not in STATIC and g.kind!=only)
    try: res,_=S.fit_draw(d,frame_of((name,"equal40",J),0),J,family,mech,exclude=drop)
    except Exception as e: return [((family,name,"refused "+only+" "+type(e).__name__),J,"-")]
    return [((family,name,e.kind),J,str(res.estimates[e.name].support.label)) for e in S.estimands(name) if e.name in res.estimates]
def coef(fit,name,J):
    warnings.simplefilter("ignore")
    try: res=M.fit_draw(fit,law.DESIGNS_BY_NAME[name],J,frame_of((name,"equal40",J),0))
    except Exception as e: return [((M.family_of(fit),name,"refused "+type(e).__name__),J,"-")]
    return [((M.family_of(fit),name,"msm_"+fit.rsplit("_",1)[1]),J,str(x.support.label)) for x in res.estimates.values()]
D=sorted({k[1] for k in E}); kinds=sorted({g.kind for n in D for g in law.regimens(law.DESIGNS_BY_NAME[n])}-set(STATIC)); print(kinds)
half=int(sys.argv[1])
if half<2: jobs=[(read,(f,n,J,m,o)) for f in("ltmle_in_sample","ltmle_cross_fitted") for n in D[half::2] for J in(20,39) for m in("estimated","known") for o in kinds]
else: jobs=[(coef,(f,n,J)) for f in M.FITS for n in M.DESIGNS for J in((39,) if half==2 else (20,))]
c=collections.defaultdict(collections.Counter)
for part in Parallel(2)(delayed(f)(*a) for f,a in jobs):
    for k,J,l in part:
        if k in E and J>=E[k] or "refused" in k[2]: c[k][l]+=1
print("jobs",len(jobs),"entries read",sum(k in E for k in c),"of",len(E))
for k,v in sorted(c.items()):
    if v["supported"] or "refused" in k[2]: print(k,E.get(k),dict(v))
import json; json.dump([[*k,dict(v)] for k,v in c.items()],open(f"/tmp/w/rep/sup{half}.json","w"))
