"""python cells.py tmle. Only committed S-l2 output, no sampling."""
import csv, gzip, io, sys, time
from collections import Counter
from pathlib import Path
import polars as pl
import numpy as np
from scipy.stats import t,binom,norm
start=time.process_time()
p=Path(sys.argv[1])/"tests/canonical/few_cluster_longitudinal_designs"
c=pl.col
a=pl.scan_parquet(p/"property-audit*.parquet").filter(c("kind").is_in(["stochastic_contrast","arm_mean_always_never"])).select(
    c("estimate_cell").alias("cell"),"replicate","kind","reference_df","trigger","estimate","truth","std_error").collect()
print(a.shape,flush=True)
f=a.filter(c("kind")=="arm_mean_always_never").select(c("cell").alias("fixed"),"replicate",c("reference_df").alias("dfF"),c("trigger").alias("whyF"))
b=a.filter(c("kind")=="stochastic_contrast").with_columns(
 c("cell").str.replace("ate_regimen",pl.when(c("cell").str.contains("_end-")).then(pl.lit("ey_regimen")).when(c("cell").str.contains("_competing-")).then(pl.lit("cif_regimen")).otherwise(pl.lit("risk_regimen"))).str.replace("stochastic vs ","").alias("fixed"))
del a
b=b.join(f,on=["fixed","replicate"],how="left",validate="1:1")
del f
print("paired",b.height,b["dfF"].null_count(),"missing dfF",flush=True)
z=(b["estimate"]-b["truth"]).abs().to_numpy()/b["std_error"].to_numpy()
df=b["reference_df"].to_numpy()
dfF=b["dfF"].to_numpy()
shown=b["trigger"].is_null().to_numpy()
guard=(b["whyF"].fill_null("")=="no_cluster_variance").to_numpy() & shown
old=shown & (z<=t.ppf(.975,df))
equal=b["cell"].str.contains("__equal40").to_numpy()
# At equal site sizes the sandwich df cap is J-2. Under BASE's fixed-arm
# rule its shown mean gives the arm df. Unequal sites can have a curve cap:
# min(old df, fixed mean df) is a lower bound on the contrast df, not equality.
possible=shown & ~guard & (dfF<df)
gain=possible & ~old & (z<=t.ppf(.975,dfF))
b=b.with_columns(guard=guard,losthit=guard & old,lower=possible,gain=gain,
 oldK=np.where(shown,df+2,np.nan),fixedK=np.where(shown & np.isfinite(dfF),dfF+2,np.nan))
agg=b.group_by("cell").agg(pl.len(),*[c(k).sum() for k in ("guard","losthit","lower","gain")],
 c("oldK").drop_nans().min(),c("fixedK").drop_nans().min())
print("equal guards,df changes,widened hits",int((equal&guard).sum()),int((equal&possible).sum()),int((equal&gain).sum()))
print("audit total",agg.select(pl.exclude("cell","oldK","fixedK").sum()).rows())
print("equal below J",b.filter(c("cell").str.contains("__equal40") & c("trigger").is_null() & (c("reference_df")+2<c("cell").str.extract("__j([0-9]+)",1).cast(pl.Int32)-1e-8)).height)
print("example",b.filter(c("guard")).select("cell","replicate","reference_df","whyF").head(2).rows())
table={r[0]:r[1:] for r in agg.iter_rows()}
del b
fixed_rows=pl.scan_parquet(p/"property-moments*.parquet").filter(c("cell").str.contains(r"-(ey|risk|cif)_regimen\[(always|never)")).group_by("cell").agg(c("withheld").sum(),c("present").sum()).collect()
fixed={k:(int(h),int(n)) for k,h,n in fixed_rows.iter_rows()}
props={}
for r in csv.DictReader((p/"properties.csv").open()):
    if "stochastic" not in r["cell"]: continue
    k,arm=r["cell"].rsplit("__",1)
    props.setdefault(k,{})[arm]=r
deferred={r["cell"] for r in csv.DictReader((p/"property-not-decided.csv").open()) if "stochastic" in r["cell"]}
print("decided",len(props),"deferred",len(deferred),"audit unmatched",len(set(table)-set(props)-deferred))
looks=pl.read_parquet(p/"property-looks.parquet").filter(c("cell").str.contains("stochastic vs")).group_by("cell").agg(c("G1_point").sort_by("look").last(),c("look").max())
last={k:(g,n) for k,g,n in looks.iter_rows()}
counts=Counter()
out=io.StringIO()
w=csv.writer(out,lineterminator="\n")
w.writerow(("stem","oldK","newK","positive","control","can_turn","audit_n","guard","hit_loss","df_lower_candidates","hit_gain_candidates","min_old_df_plus2","min_fixed_df_plus2","look","G1_slack_hits","screen","fixed_withheld","fixed_present"))
risk=set()
print("unmatched examples",sorted(set(table)-set(props)-deferred)[:2])
for k in sorted(set(props)|deferred|set(table)):
    j=int(k.split("__j")[-1])
    design=str(j) if "__equal40" in k else "D"
    pair=" vs " in k
    level="L3" if "_l3_" in k else "L2"
    rows=props.get(k,{})
    pos=rows.get("t_reference",{})
    control=rows.get("iid_t_control",{})
    pv=pos.get("gated_decision","deferred")
    cv=control.get("gated_decision","deferred")
    counts["pairs" if pair else level,pv=="deferred"]+=1
    new="min("+design+",F)" if pair else design
    turn=("possible" if rows else "no verdict") if pair else "no"
    assert not rows or set(rows)=={"t_reference","iid_t_control"}
    if not rows and k not in deferred: pv=cv="audit only"
    values=[""]*12
    if pair and k in table:
        n,guards,miss,lower,gain,oldmin,fmin=table[k]
        look=slack=""
        screen="no verdict"
        fixedname=k.replace("ate_regimen",("ey" if "_end-" in k else "cif" if "_competing-" in k else "risk")+"_regimen").replace("stochastic vs ","")
        h,present=fixed[fixedname]
        if rows:
            assert guards<=h
            point,look=last[k]
            assert look==int(pos["decision_look"])
            alpha=norm.sf(2.584 if pos["final_look"]=="True" else 3.89)
            needed=int(binom.isf(alpha,look,.90))+1
            slack=round(point*look)-needed
            screen="not a pass" if pv!="pass" else "no adverse G1 signal"
            if pv=="pass" and cv=="pass": counts["joint pass"]+=1
            if pv=="pass" and slack>=0 and (miss-gain)*look>slack*n:
                screen="inspect"
                risk.add(k)
                counts["flagged jointly passing",cv=="pass"]+=1
                counts["flagged final",look==8000]+=1
            if h==0 and present==int(pos["requested_draws"]):
                turn="pass protected" if pv==cv=="pass" else "widen only"
            elif pv=="pass" and slack>=h+max(0,int(pos["requested_draws"])-present):
                turn="G1 protected; ratios exposed"
            counts["turn",turn]+=1
            counts["guard_cells",guards>0]+=1
            counts["df_candidates",lower>0]+=1
            counts["screen",screen]+=1
        values=[n,guards,miss,lower,gain,oldmin,fmin,look,slack,screen,h,present]
    if pair and k not in table: counts["missing audit",pv]+=1
    w.writerow([k,design,new,pv,cv,turn]+values)
assert not (set(props)&deferred)
assert all(" vs " not in k or k in table for k in props)
print(counts)
for k in sorted(risk)[:5]: print("inspect",k,table[k],last[k])
print("timing full CPU hours",sum(float(r["cpu_seconds"]) for r in csv.DictReader((p/"property-timing.csv").open()))/3600)
data=gzip.compress(out.getvalue().encode(),mtime=0)
print("ledger bytes",len(data),"cpu",time.process_time()-start)
assert len(data)<1000000
Path(__file__).with_name("cells.csv.gz").write_bytes(data)
