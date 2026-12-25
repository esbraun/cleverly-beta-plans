import pandas as pd,glob,os,collections
G=collections.defaultdict(list)
for f in sorted(glob.glob('/tmp/census/adv/*.parquet')): G[os.path.basename(f).rsplit('_',1)[0]].append(pd.read_parquet(f))
for k,v in G.items():
    D=pd.concat(v); s=lambda q:f"{q.c.mean():.3f}/{q.u.mean():.3f}({len(q)})" if len(q) else "-"
    print(k,"all",s(D),"z",s(D[D.z]),"| R0",s(D[~D.z&(D["min"]>=.95)]),*[f"{m} {s(D[D[m]>=.95])} z:{s(D[D.z&(D[m]>=.95)])}" for m in ("share","whole","min")])
