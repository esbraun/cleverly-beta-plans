import subprocess,io,pandas as pd,sys
fr=[]
for k,s in (("W","l3-rerun"),("V","l3-rerun2")):
  for i in range(8):
    ref=f"refs/tmp/{k}{i}"
    names=[n for n in subprocess.run(["git","ls-tree","-r","--name-only",ref,f"rows/X54/diag/{s}/run"],capture_output=True,text=True).stdout.split() if n.endswith("key.csv")]
    p=subprocess.run(["git","cat-file","--batch"],input="\n".join(f"{ref}:{n}" for n in names),capture_output=True,text=True).stdout
    for chunk,n in zip(p.split(" blob ")[1:],names):
        body=chunk.split("\n",1)[1]; body=body[:int(chunk.split("\n",1)[0])]
        d=pd.read_csv(io.StringIO(body)); d["key"]=n.split("/")[-2]; d["run"]=k; fr.append(d)
d=pd.concat(fr); d.to_csv("/tmp/r/t/timing.csv",index=False)
d["cf"]=d.fit.str.contains("cross"); d["h"]=d.cpu_seconds/3600; d["cap"]=d.h/d.replicates*8000
print(d.head(3)); print(d.groupby("run")[["h","cap"]].sum(), d.groupby("run").size()); print(d.groupby(["run","cf"])[["h","cap"]].sum(), d.groupby(["run","cf"]).size()); print(d.replicates.value_counts().head(8))
