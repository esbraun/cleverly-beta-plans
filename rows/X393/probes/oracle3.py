from frequency3 import rows
from collections import Counter
a=list(rows("-bound","bound"))
for name in ("ey_regimen[one]","ate_regimen[one vs zero]"):
    allrows=Counter()
    print(name,"shown status BD B D neither, paired covers BD B D neither, silent by archive flag, silent paired covers BD B D neither")
    def counts(c):
        return [c[i,k] for i,k in [(1,1),(1,0),(0,1),(0,0)]]
    for j in (8,20):
        for p in (.05,.08,.10,.15):
            show,cover,flag=Counter(),Counter(),Counter()
            for r in a:
                if (r["J"],r["p"])!=(j,p): continue
                truth=p if name.startswith("ey") else p-.32
                ci=[r[t][name][2] for t in "bd"]
                show[tuple(map(bool,ci))]+=1
                if all(ci):
                    pair=tuple(lo<=truth<=hi for lo,hi in ci)
                    cover[pair]+=1
                    if not r["full"] and r["open"]:
                        flag[pair]+=1
            allrows.update(flag)
            print(j,p,counts(show),counts(cover),sum(flag.values()),counts(flag))
    print("silent",counts(allrows))
