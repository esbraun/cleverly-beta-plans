import pandas as pd,glob,os,collections
G=collections.defaultdict(list)
for f in glob.glob('/tmp/census/smb/*.parquet'): G[os.path.basename(f).rsplit('_',1)[0]].append(pd.read_parquet(f))
s=lambda q:f"{(q.p<.05).mean():.3f}({len(q)})" if len(q) else "-"
for k,v in sorted(G.items()):
    D=pd.concat(v); q=D[D["clip"]<=.05]
    print(k,"all",s(D),"clip>5%",s(D[D["clip"]>.05]),"| under 5%:",s(q),"R>=.95",s(q[q.R>=.95]),"R<.95",s(q[q.R<.95]),"R<.6",s(q[q.R<.6]),"bias>.329se",s(q[q.b>.329]),"bias<=",s(q[q.b<=.329]),"mean r01",round(D.r01.mean(),3),"med clip",round(D["clip"].median(),4))
