"""Loss of coverage of form x against tmle in results-rev4.txt, by learner, rows and folds, with and without the duplicate law (strong continuous = two continuous)."""
import re,numpy as np,collections
sec=collections.defaultdict(dict);cmd=""
for l in open("../../evidence/results-rev4.txt"):
    if l.startswith("==="): cmd=l
    m=re.match(r"(\w+) (\w+) (\w+) (\d+) folds (\d)",l)
    if m: h=m.groups()
    m=re.match(r"  (tmle|x) +cover ([\d. ]+)\|.*spread/tmle ([\d. ]+)\|",l)
    if m: sec[cmd][h,m[1]]=(np.fromstring(m[2],sep=" "),np.fromstring(m[3],sep=" "))
for c,d in sec.items():
    G=collections.defaultdict(list)
    for (h,k) in d:
        if k=="x": G[h[2],h[3],h[4]].append((h[0],h[1],d[h,"tmle"][0]-d[h,"x"][0],d[h,"x"][1]))
    print(c.strip()[-70:])
    for k,v in G.items():
        a=np.concatenate([x[2] for x in v]);u=np.concatenate([x[2] for x in v if x[:2]!=("strong","continuous")])if any(x[:2]!=("strong","continuous") for x in v) else a
        print("  ",k,f"coefs {a.size} mean {a.mean():.4f} worst {a.max():.3f} | without the duplicate: {u.size} mean {u.mean():.4f} | largest spread {max(x[3].max() for x in v):.3f}")
