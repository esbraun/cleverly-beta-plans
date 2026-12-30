import json,collections
L=lambda t:{k:v for j in(0,1) for k,v in json.load(open(f"/tmp/r/{t}-{j}.json")).items()}
n,b=L("x382"),L("base"); c=collections.defaultdict(collections.Counter); worst=collections.defaultdict(float); se=collections.defaultdict(float)
dec=lambda o:{k:v[3:6]+[v[2] is None] for k,v in o.items()} if isinstance(o,dict) else o
for k in n:
    s,m,v=k.split("|")
    if v in("positive","unweighted","varied"): c[m][v+(" =base" if n[k]==b[k] else " DIFF")]+=1
    if v=="masked" and "msm" in m: c[m]["msm masked "+("=base" if n[k]==b[k] else "DIFF")]+=1
    if v in("masked","cl masked"):
        q=k.replace("masked","deleted")
        if "folds" in m: 
            if n[k]!=b[k]: c[m]["folds changed"]+=1
            continue
        c[m][v+(" =del" if dec(n[k])==dec(n[q]) else " !=del")]+=1; c[m][v+" base"+(" =del" if dec(b[k])==dec(b[q]) else " !=del")]+=1
        if isinstance(n[k],dict) and isinstance(n[q],dict):
            for e in n[k]:
                if isinstance(b[k],dict): worst[m]=max(worst[m],abs(n[k][e][0]-b[k][e][0]))
                x,y=n[k][e][1],n[q][e][1]
                if x and y: se[m]=max(se[m],abs(x/y-1))
    if isinstance(n[k],list): c[m]["refused "+v+": "+n[k][1][:70]]+=1
for m in c: print(m,dict(c[m]),"shift %.1e se/deleted %.4f"%(worst[m],se[m]))
