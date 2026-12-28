"""The registered contrast taper vs mix in the samples with an empty history: rev 9 and rev 10, and coverage."""
import json,glob,numpy as np,pandas as pd,sys
L=[json.loads(l) for f in glob.glob("reg?.jsonl") for l in open(f)]
s={}
for d in L:
    if d.get("what")=="plan": s.setdefault(d["replicate"],{})[d["plan"]]=d["shift"]
    if d.get("what")=="estimate" and "taper vs mix" in d["name"]: s.setdefault(d["replicate"],{})["new"]=d["B"]
f=pd.read_parquet(sys.argv[1]); f=f[(f.scenario.astype(str)=="sdr_policy_k5")&(f.implementation.astype(str)=="cleverly-long-horizon-sdr")]
print(sorted(set(f.estimand.astype(str))))
for est in ("ate_regimen[taper vs mix]","ate_regimen[taper vs mix]__bca"):
    g=f[f.estimand.astype(str)==est].set_index("replicate"); 
    if g.empty: continue
    w=f[f.estimand.astype(str)=="ate_regimen[taper vs mix]"].set_index("replicate")
    t=pd.DataFrame({r:dict(old=(v.get("mix",0)+v.get("taper",0))/w.std_error[r],new=v.get("new",0.),cov=g.covered[r],z=(w.estimate[r]-w.truth[r])/w.std_error[r],se=w.std_error[r]) for r,v in s.items()}).T
    n=t[(t.old>=.5)&(t.new<.5)]
    print(est,"fits",len(t),"all 1200 coverage %.4f"%g.covered.mean(),"empty-history samples %.3f"%t["cov"].mean(),"rev 9 withholds",(t.old>=.5).sum(),"newly shown",len(n),"covered",n["cov"].sum(),"mean z %.2f"%n.z.mean(),"| shown by both",(t.old<.5).sum(),"covered",t[t.old<.5]["cov"].sum(),"| max new B %.2f"%t.new.max(),"| se newly shown/all %.2f"%(n.se.mean()/w.std_error.mean()),"corr est,se %.2f"%np.corrcoef(w.estimate,w.std_error)[0,1])
    q=w.std_error<=w.std_error.quantile(.2); print("   lowest fifth of the standard errors over all 1200: coverage %.3f"%g.covered[q].mean())
