import pandas as pd,glob
d=pd.concat(map(pd.read_csv,glob.glob("c399-*.csv")));d["hit"]=d.truth.between(d.lo,d.hi);d["L"]=d.hi-d.lo
d["seen"]=["empty" if m==0 else "zeros" if e==0 else "ones" if e==m else "mixed" for m,e in zip(d.m,d.ev)]
g=lambda k:d.groupby(k).agg(n=("hit","size"),hit=("hit","sum"),L=("L","median")).round(2)
print(pd.concat([g(["j","target"]),],axis=1).T.to_string());print(g(["j","target","hide"]).unstack().to_string());print(g(["j","target","seen"]).hit.unstack().to_string(),g(["j","target","seen"]).n.unstack().to_string(),sep="\n")
