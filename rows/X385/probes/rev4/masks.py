"""Mask the pilot and property draws of every reachable non-projection entry.
No study fits. Resume by key. Run from the workspace root.
"""
from collections import defaultdict
from pathlib import Path
import csv, gzip, re
from time import process_time
import numpy as np
from cleverly import _inference_status as S
from tests.studies import few_cluster_longitudinal_designs as D
from tests.studies import clustered_panel_laws as law

here = Path(__file__).parent
root = Path("tmle/tests/canonical/few_cluster_longitudinal_designs")
plans = ("rule","adverse","stochastic")
kinds = {p+"_"+x for p in ("rule","stochastic") for x in ("mean","contrast")}
# Construct the same arrays without constructing a pandas frame for each draw.
import inspect
scope = dict(vars(law))
exec(inspect.getsource(law.draw).replace("return pd.DataFrame({name: frame[name] for name in order})",
                                         "return frame"), scope)
arrays = scope["draw"]


def flag(d, x, wanted):
    """Finite A at t implies alive entering t. Finite outcome also requires uncensored."""
    found = set()
    T = [x[f"A{t}"] for t in range(1,d.nodes+1)]
    for plan in law.regimens(d):
        if plan.name not in wanted: continue
        live = np.ones(len(T[0]),bool)
        for t,a in enumerate(T,1):
            if plan.kind == "stochastic":
                live &= (a==0)|(a==d.top)
            else:
                live &= a==law.rule_level(plan,d,t,x["W1"],x["W2"],x.get(f"L{t}",0))
            if t not in D.horizons(d): continue
            cols = (["Y"] if d.outcome=="end" else [f"Y{t}"] if d.outcome=="survival"
                    else [f"R{t}",f"D{t}"])
            for cause,col in zip(D.causes(d),cols,strict=True):
                y = x[col]
                keep = live & np.isfinite(y)
                # Need two values overall. For each level record presence of zero and one.
                yes = keep & (y==1)
                no = keep & (y==0)
                if not (yes.any() and no.any()): continue
                for b in T[:t]:
                    if any((yes & (b==val)).any() != (no & (b==val)).any()
                           for val in (0,d.top)):
                        found.add((plan.name,t,cause))
                        break
    return found


def requests():
    by_name = {d.name:{e.name:e for e in D.estimands(d.name)}
               for d in law.DESIGNS_BY_NAME.values() if not d.continuous}
    tasks = defaultdict(lambda:defaultdict(dict))
    def add(phase,name,sz,j,fit,est,n):
        if name not in by_name: return
        e = by_name[name][est]
        if e.kind not in kinds: return
        f = D.family_of(fit)
        low = S.LONGITUDINAL_ESTIMAND_FLOORS[f,law.DESIGNS_BY_NAME[name].package,e.kind]
        if low>=40 or (phase=="property" and j<low): return
        w = tasks[phase,name,sz,j][f,e.kind]
        x = e.regimen,e.horizon,e.cause
        assert x[0] in plans
        w[x] = max(w.get(x,0),n)
    with gzip.open(root/"pilot-cells.csv.gz","rt",newline="") as src:
        for r in csv.DictReader(src):
            phase = "step" if r["sizes"] in D.STEP_LAWS else "pilot"
            add(phase,r["design"],r["sizes"],int(r["clusters"]),r["fit"],r["estimand"],int(r["draws"]))
    with (root/"properties.csv").open(newline="") as src:
        for r in csv.DictReader(src):
            if r["role"] not in ("positive","control"): continue
            fit,name,suffix = r["cell"].split("-",2)
            est,sz,j = re.fullmatch(r"(.*?)__(\w+?)__j(\d+)__.*",suffix).groups()
            add("property",name,sz,int(j),fit,est,int(float(r["decision_look"])))
    return tasks


def run():
    tasks = requests()
    path = here/"masks.csv"
    saved = list(csv.DictReader(path.open())) if path.exists() else []
    done = {(r["phase"],r["name"],r["size"],int(r["j"])) for r in saved}
    hit = {(r["phase"],r["name"],z) for r in saved for z in r["hits"].split()}
    with path.open("a",newline="") as out:
        writer = csv.writer(out,lineterminator="\n")
        if not saved: writer.writerow("phase name size j draws hits first cpu".split())
        for key in sorted(tasks,key=lambda k:(["step","pilot","property"].index(k[0]),k[1],k[3],k[2])):
            phase,name,sz,j = key
            if key in done: continue
            d = law.DESIGNS_BY_NAME[name]
            base = D.STEP_LAWS.get(sz,sz)
            step = base!=sz
            stream = D.PROPERTY_STEP_STREAM if step and phase=="property" else phase
            label = base if phase=="step" else sz
            work = {f+"/"+k:w for (f,k),w in tasks[key].items() if (phase,name,f+"/"+k) not in hit}
            if not work: continue
            active = {x[0] for w in work.values() for x in w}
            first = {}
            start = process_time()
            for i in range(max(max(w.values()) for w in work.values())):
                seed = D.draw_seed(name,label,j,i,stream)
                args = d,j,base,seed
                latent = "step" if step else "scaled"
                x = arrays(*args,latent=latent)
                if i==0:
                    check = law.draw(*args,latent=latent)
                    assert all(np.array_equal(x[c],check[c].to_numpy(),equal_nan=True) for c in check)
                found = flag(d,x,active)
                for z,w in list(work.items()):
                    if any(w.get(q,0)>i for q in found):
                        hit.add((phase,name,z))
                        first[z] = i
                        del work[z]
                if not work: break
            writer.writerow([*key,i+1," ".join(first)," ".join(map(str,first.values())),
                             round(process_time()-start,4)])
            out.flush()
    print("finished masks",len(tasks),"candidate keys",len(hit),"phase hits")


if __name__=="__main__":
    run()
