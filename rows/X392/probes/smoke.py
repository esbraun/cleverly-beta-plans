"""Paired replay of registered seed prefixes. One aggregate per group, restart by key."""
from routes import *
import routes as t
from pathlib import Path
import json
from tests.studies import projection_thin_cells as thin, projection_thin_cells_properties as props
from tests.studies import few_cluster_point_estimands as few
from cleverly._inference_status import POINT_ESTIMAND_FLOORS
opt="projection_log_ratio"
def pair(key,j):
    if len(key)==1:
        name=key[0]
        if name=="primary":
            return {r["estimand"]:r for r in thin.primary_rows("packed_ratio",j)}
        return {r["cell"]:r for r in props._fit((name,j,thin.CELLS[name].kept,thin.PROPERTY_SEED),None)}
    fit,name,n=key
    d=few.draw(name,n,opt,few.draw_seed(name,opt,n,j,"property"))
    return {r["cell"]:r for r in few.fit_rows(fit,opt,name,n,j,d,requested=8000)}
def run(key,j0,N):
    c={}
    start=time.process_time()
    errors=Counter()
    for j in range(j0,j0+N):
        runs=[]
        for t.enabled in (False,True):
            history.clear()
            try:runs.append(pair(key,j))
            except Exception as err:
                errors[type(err).__name__+" "+str(err).splitlines()[0][:90]]+=1
        if len(runs)!=2:continue
        assert history
        a,b=runs
        for name,x in a.items():
            y=b[name]
            z=c.setdefault(name,Counter())
            z["n"]+=1
            z["replaced"]+=int(x["estimate"]!=y["estimate"])
            z["moved"]+=int(not np.isclose(x["std_error"],y["std_error"],rtol=1e-9,atol=1e-12,equal_nan=True))
            z["hit"]+=int(y["covered"])-int(x["covered"])
            z["flips"]+=int(y["covered"]!=x["covered"])
            z["lost"]+=int(y.get("withheld",0)>x.get("withheld",0))
            z["gain"]+=int(y.get("withheld",0)<x.get("withheld",0))
            z["attempt"]+=int(y.get("fit_attempts",0)-x.get("fit_attempts",0))
            for p,r in zip(["a","b"],runs):
                v=r[name]
                z[p+"sq"]+=float(v["std_error"])**2
                z[p+"width"]+=float(v.get("width",0))
                z[p+"hit"]+=int(v["covered"])
            if x["std_error"]>0:
                delta=abs(y["std_error"]/x["std_error"]-1)
                z["max"]=max(z["max"],delta)
    return dict(key=key,j=j0,N=N,cpu=time.process_time()-start,errors=errors,counts=c)
if __name__=="__main__":
    f=Path(__file__).with_suffix(".txt")
    done={ (tuple(v["key"]),v["j"]) for v in map(json.loads,f.read_text().splitlines()) } if f.exists() else set()
    keys=[("packed_ratio",),("primary",),("rows_ratio_32",),("rows_ratio_60",)]
    keys+=sorted({(fit,name,n) for fit,o,name,n in few.grid() if o==opt and few.mechanism(fit)=="known"})
    for j0 in [0,2,10,30,50,100,150,200,250,300,350]:
        for k in keys:
            n=400 if k==("packed_ratio",) else (30 if len(k)==1 else 10)
            if j0>=n or (k,j0) in done:continue
            N={0:2,2:8,10:20,30:20}.get(j0,50)
            v=run(k,j0,N)
            if v["errors"]:print(k,v["errors"],flush=True)
            with f.open("a",newline="\n") as out:print(json.dumps(v),file=out)
        print("through",j0,flush=True)
