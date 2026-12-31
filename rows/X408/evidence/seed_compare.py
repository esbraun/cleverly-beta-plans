import json,sys,itertools
def load(n): return [r for s in ("770401","770402") for r in map(json.loads,open(f"{n}.{s}.jsonl"))]
R={n:load(n) for n in("u1","u2","f1","f2","fp")}
for a,b in (("u1","u2"),("f1","f2"),("f1","fp")):
    over=0;mx=0;st=0;fits=0;full=0;missing=0
    for x,y in zip(R[a],R[b],strict=True):
        assert (x["i"],x["n"],x["full"],x["seen"])==(y["i"],y["n"],y["full"],y["seen"])
        if a=="f1": full+=x["full"]
        X,Y=x["causes"],y["causes"]
        if not(isinstance(X,dict) and isinstance(Y,dict)): missing+=1; continue
        fits+=1
        g=max(abs(X[k][j]-Y[k][j]) for k in X if "regimen[" in k for j in(0,1))
        an=max(abs(x["any"][k][j]-y["any"][k][j]) for k in x["any"] if "regimen[" in k for j in(0,1)) if isinstance(x["any"],dict) else 0
        g=max(g,an)
        fn=[(X[k],Y[k]) for k in("T","dT","S","1-2","logT","rmst","drmst","seen") if X.get(k) and X[k][0]!="error" and Y[k][0]!="error"]
        g=max([g]+[abs(p[j]-q[j]) for p,q in fn for j in(0,1)])
        over+=g>1e-9;mx=max(mx,g); st+=any(X[k][2:]!=Y[k][2:] for k in X if "regimen[" in k)
    print(a,b,"fits",fits,"missing",missing,"over 1e-9:",over,"largest",f"{mx:.3g}","reported status moved",st,"full",full)
print("exact records in prototype:",sum(bool(r.get("exact")) for r in R["fp"]),"of",len(R["fp"]))
