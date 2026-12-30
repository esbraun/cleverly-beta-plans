"""Upper count of registered cleverly fits per study: primary scenario x replicate, plus every property cell's draws,
and a lower figure that shares draws between cells of one property, scenario stem and size (max over cells)."""
import glob,os,re,sys,pandas as pd,pyarrow.parquet as pq
root="/tmp/w/tmle/tests/canonical/"; S="/tmp/w/tmle/tests/studies/"
mix=re.compile(r"Rule\(|Stochastic|LearnedRule|learned_rule|IPSI|ipsi|tilt|Tilt|Policy|MTP|OptimalRule|Regimen|NaturalCourse|Shift")
rows=[]
for d in sorted(glob.glob(root+"*/manifest.json")):
    n=os.path.basename(os.path.dirname(d)); mods=[S+n+".py",S+n+"_properties.py"]
    src="".join(open(m).read() for m in mods if os.path.exists(m))
    prim=0
    f=root+n+"/replicates.parquet"
    if os.path.exists(f) and os.path.getsize(f)>5:
        t=pd.read_parquet(f,columns=["implementation","scenario","replicate"]); t=t[t.implementation.astype(str).str.contains("cleverly")] 
        prim=len(t.drop_duplicates())
    up=lo=0; f=root+n+"/properties.csv"
    if os.path.exists(f) and os.path.getsize(f)>5:
        p=pd.read_csv(f,low_memory=False); p["n"]=p["n"] if "n" in p else 0; p["replicates"]=p["replicates"] if "replicates" in p else (p["requested_draws"] if "requested_draws" in p else 0); p["property"]=p["property"] if "property" in p else ""; up=int(p.replicates.fillna(0).sum()); lo=int(p.groupby(["property","n"]).replicates.max().sum())
    rows.append((n,bool(mix.search(src)),bool(re.search(r"supplies_inference|inference_status|simultaneous|constant_|withheld|\.band|cluster_interval",src)),bool(re.search(r"\b(TMLE|DRTMLE)\(",src)),prim,lo,up))
o=pd.DataFrame(rows,columns="study mixed status point prim lo up".split()); o.to_csv("/tmp/w/rep/fits.csv",index=False)
print(len(o)); print(o.groupby(["mixed","status"])[["prim","lo","up"]].agg(["size","sum"]).to_string())
print(o[o.mixed].sort_values("up",ascending=False).to_string(max_rows=130))
