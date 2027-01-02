import collections as C
import json,sys

tab=C.defaultdict(C.Counter)
for line in sys.stdin:
    (a,f,z,j,l),i,rows=json.loads(line)
    for x in rows:
        if x.get("hit") is None: continue
        codes={b[0] for b in x["codes"]}
        if codes-{"few_clusters"}: continue
        e=x["eff"]
        band=next(h for h in (9,15,20,30,39.5,100) if e<h)
        for key in ("total",f,x["kind"],str(band),f+"/"+str(band),str(a)+"/"+f):
            d=tab[key]
            for rule,ok in (("eligible",True),("old",not codes),("new",e>=20),
                            ("released",e>=20 and codes)):
                if ok:
                    d[rule]+=1
                    d[rule+"H"]+=x["hit"]
for key,d in sorted(tab.items()):
    print(key,*(f'{d[r+"H"]}/{d[r]}' for r in ("eligible","old","new","released")))
