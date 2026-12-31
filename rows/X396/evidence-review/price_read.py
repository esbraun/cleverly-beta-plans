import json,glob,numpy as np
R=[json.loads(l) for f in glob.glob("p[0-9].txt") for l in open(f)]
print("quantiles 0, .1, .5, .9, 1 of the length of the repaired median interval over: main's median, main's first split, main's widest split, 3.92 true SE; then main's median over 3.92 true SE; hits main, repaired")
for k in ("long","point"):
    v=[r for r in R if r["kind"]==k]
    print(k,len(v),{n:[round(float(x),3) for x in np.quantile([r[n] for r in v],[0,.1,.5,.9,1])] for n in ("vs_main","vs_one","vs_max","vs_true","main_true")},sum(r["hit0"] for r in v),sum(r["hit"] for r in v))
    print(" widest over main:",[{a:round(b,3) for a,b in r.items() if a!="kind"} for r in sorted(v,key=lambda r:-r["vs_main"])[:2]])
