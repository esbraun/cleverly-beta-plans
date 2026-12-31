import tarfile,json
from pathlib import Path
from collections import Counter
def rows(tag,prefix):
    with tarfile.open(Path(__file__).parent/"settle"/("draws"+tag+".tar.xz"),"r|xz") as t:
        for m in t:
            if m.name.startswith(prefix):
                yield from map(json.loads,t.extractfile(m))
if __name__=="__main__":
    d=list(rows("","main-screen"))
    assert all(not x["opts"] for x in d)
    print("defaults",len(d),Counter(x["cell"] for x in d if "error" not in x["out"]))
    a=list(rows("-bound","bound"))
    print("J p total open_refit_only shown_both b_only d_only neither (in open_refit_only)")
    for j in (8,20):
        for p in (.05,.08,.10,.15):
            g=[r for r in a if (r["J"],r["p"])==(j,p)]
            s=[r for r in g if not r["full"] and r["open"]]
            c=Counter(tuple(bool(r[t]["ey_regimen[one]"][2]) for t in "bd") for r in s)
            print(j,p,len(g),len(s),*[c[i,k] for i,k in [(1,1),(1,0),(0,1),(0,0)]])
