"""Audit real public losses and the sizes of the registered-study screens."""
from pathlib import Path
from collections import Counter
import json
base=Path(__file__).parent
def read(name):
    with (base/name).open() as h:
        for line in h:
            yield json.loads(line)
def study():
    runs=list(read("replay.ndjson"))
    print("replay attempts with coefficients",Counter(x["id"] for x in runs))
    for study in sorted(set(x["name"].split(".")[0] for x in runs)):
        part=[x for x in runs if x["name"].split(".")[0]==study]
        print(study,len(part),*[sum(x[k] for x in part) for k in ("causes","terms","small","clip","floor","pre")])
    times={p.stem:[i["sec"] for i in read(p.name)] for p in base.glob("*.jsonl")}
    print("logged CPU hours",sum(map(sum,times.values()))/3600)
    print("10000 pairs C1-C9 CPU hours",sum(10000*sum(times[k])/len(times[k]) for k in ["C"+str(i) for i in range(1,9)]+["G1"])/3600)
def public():
    a={i["s"]:i["data"] for i in read("ordinary.jsonl")}
    b=list(read("public.ndjson"))
    print("public CPU hours",sum(i["sec"] for i in b)/3600)
    print("warnings",Counter(tuple(i["warn"]) for i in b))
    print("bound",b[0]["b"])
    for key in b[0]["terms"]:
        flags=Counter()
        for row in b:
            v=row["terms"][key]
            if key in a[row["s"]]:
                other=a[row["s"]][key]
                assert all(abs(v[k]-other[k])<1e-12 for k in ("R","H","psi","T2","hold"))
                if v["shown"]: assert v["ci"]==[v["lo"],v["hi"]]
            flags[v["shown"],v["hold"],v["T2"],v["label"],v["status"]]+=1
        print(key,flags)
    for rule in ("low","joint","both","sparse only"):
        def flag(v):
            return v["shown"] and {"low":v["R"]<.95,"joint":v["hold"],"both":v["hold"] or v["T2"],"sparse only":v["T2"] and not v["hold"]}[rule]
        ids=[r["s"] for r in b if any(map(flag,r["terms"].values()))]
        print(rule,len(ids),ids)
        for k in ("always","first","second"):
            vs=[a[r["s"]][k] for r in b if flag(r["terms"][k])]
            print(k,len(vs),sum(v["lo"]<=v["t"]<=v["hi"] for v in vs))
    import numpy as np
    from scipy.special import expit
    x,w=np.polynomial.hermite_e.hermegauss(64)
    w=w/w.sum()
    slope=0.
    for first in (0,1):
        p=expit(-.2+.6*x+.8*first)
        for last in (0,1):
            eta=-.5+.7*x+.4*first+.5*last
            slope+=np.dot(w*x,p*expit(eta+.6)+(1-p)*expit(eta))/4
    for lose in (True,False):
        kept=[r["terms"]["W"] for r in b if bool(r["terms"]["W"]["T2"])==lose]
        print("W",slope,lose,len(kept),sum(v["ci"][0]<=slope<=v["ci"][1] for v in kept))
    for s in (2,26,71):
        if s<len(b):print(s,b[s]["warn"],b[s]["terms"]["always"])
if __name__=="__main__":
    study()
    public()
