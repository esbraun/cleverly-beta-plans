"""Refits of the registered cells whose interval takes the X352 rule, and their verdicts. Run from the library root of a full checkout, with
PYTHONPATH=src:.

  python registered.py run SLUG K N OUT.parquet     shard K of N (0-based): whole rows of the wanted cells, by the study's own functions
  python registered.py score SLUG OUTDIR SHARD...   splice the rows into the committed table and rerun the study's own summary

`score` refuses a missing or doubled row. It checks that the other cells keep their numbers, and prints every verdict that differs from the
committed summary. SLUG is one of the keys of STUDIES. The tilt study scores a withheld bound as a miss."""
import csv,importlib,sys,time,warnings
from pathlib import Path
from unittest.mock import patch
import numpy as np,pandas as pd
import cleverly
from cleverly.utils.quantiles import beta_quantile
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/"src")
warnings.simplefilter("ignore")
P="tests.studies.";STUDIES={"strata":("stratified_tmle_properties","tmle3_stratified"),"mar":("mar_attributable_properties",None),"ext":("ctmle_oat_per_arm_parametric_extensions_properties",None),"static":("mediation_static_properties",None),"incremental":("mediation_incremental_properties",None),"tilt":("missingness_tilt_inference",None)}
SLUG={"strata":"canonical-stratified-tmle","mar":"mar-attributable-tmle","ext":"ctmle-oat-per-arm-parametric-extensions","static":"mediation-static","incremental":"mediation-incremental","tilt":"missingness-tilt-inference"}
KEY=["property","cell","replicate"]
def wanted(s):
    with (Path(__file__).resolve().parents[2]/"evidence/build/gates.csv").open() as f: g=list(csv.reader(f))
    return {(x[1],x[2]) for x in g if x[0].replace("_","-")==SLUG[s] or (s=="strata" and x[0]=="tmle3_stratified")}
def keys(s,m,want):
    if s=="ext": ks=[(g.name,j,g.replicates) for g in m.GROUPS.values() for j in range(g.replicates)]
    else: ks=list(m.payloads() if s in("static","incremental") else m._payloads())
    names={"/".join(w) for w in want}
    return [k for k in ks if set(m._cells_of(k))&names]
def controls(s,m,rows):
    """The controls that the study derives from its positive rows, by its own function and settings."""
    if s=="strata": a=dict(labels=(*m.CALIBRATION_LABELS,*m.CROSSFIT_LABELS),efficiency_bounds=m.EFFICIENCY_SD,calibration_n=m.CALIBRATION_N)
    elif s=="mar": a=dict(labels=(m.TARGET,),efficiency_bounds={m.TARGET:m.EFFICIENCY_SD[m.TARGET]},calibration_n=m.CALIBRATION_N)
    elif s=="ext": a=dict(labels=m.CONTROL_LABELS,efficiency_bounds=m.control_bounds(),calibration_n=m.CALIBRATION_N,positive_suffix="corrected")
    else: a=dict(labels=m.study.CALIBRATION_LABELS,efficiency_bounds=m.study.EFFICIENCY_BOUNDS,calibration_n=m.study.N,positive_suffix=m.study.POSITIVE)
    have=set(rows.loc[rows.property=="interval_calibration","cell"]);a["labels"]=tuple(x for x in a["labels"] if x+"__"+a.get("positive_suffix","correctly_specified") in have)
    return m.calibration_controls(rows,m.STUDY,shrunken_se_factor=m.SHRUNKEN_SE_FACTOR,critical=m.CRITICAL,**a)
def score(s,out,shards):
    m=importlib.import_module(P+STUDIES[s][0]);d=m.STUDY.artifacts;new=pd.concat(map(pd.read_parquet,shards),ignore_index=True);key=["scenario","estimand","replicate"] if s=="tilt" else KEY
    assert not new.duplicated(key).any(),"doubled rows"
    if s!="tilt": new=new.sort_values(KEY,ignore_index=True);new=pd.concat([new,controls(s,m,new)],ignore_index=True)
    old=pd.read_parquet(d/("replicates.parquet" if s=="tilt" else "property-replicates.parquet"))
    if s=="tilt": mine=(old.implementation==m.STUDY.implementation)&(old.scenario=="natural_course")&old.estimand.isin(new.estimand.unique());want=set(new.estimand)
    else:
        have={tuple(x) for x in old[["property","cell"]].drop_duplicates().to_numpy()};want=wanted(s)&have;print("read from the summary alone",sorted(wanted(s)-have));ran={tuple(x) for x in new[["property","cell"]].drop_duplicates().to_numpy()};assert want<=ran,want-ran;mine=pd.Series([(a,b) in ran for a,b in zip(old.property,old.cell)],index=old.index)
    i=old[mine].set_index(key).sort_index();j=new.set_index(key).sort_index();print("committed rows",len(i),"rerun rows",len(j),"missing",len(i.index.difference(j.index)),"extra",len(j.index.difference(i.index)))
    assert i.index.equals(j.index),"incomplete run"
    print("largest move of an estimate",float((i.estimate-j.estimate).abs().max()))
    a=i.reset_index();b=j.reset_index();a["wider"]=(b.std_error/a.std_error).to_numpy();a["now"]=b.covered.to_numpy();a["rej"]=b.rejected.to_numpy() if "rejected" in b else 0;a["wh"]=b.withheld.to_numpy() if "withheld" in b else False
    if s!="tilt": a["wanted"]=[(x,y) in want for x,y in zip(a.property,a.cell)];q=a[~a.wanted];print("untouched cells: rows",len(q),"largest relative move of a standard error",float((q.wider-1).abs().max()) if len(q) else 0,"changed cover flags",int((q.covered!=q.now).sum()))
    g=a.groupby(["estimand"] if s=="tilt" else ["property","cell"]).agg(n=("now","size"),covered_before=("covered","mean"),covered_now=("now","mean"),se_factor=("wider","mean"),withheld=("wh","mean"));Path(out).mkdir(exist_ok=True,parents=True);g.to_csv(Path(out)/(s+"-cells.csv"));print(g.round(4).to_string())
    spliced=old.copy();pos=spliced.index[mine];look=j.reindex(pd.MultiIndex.from_frame(spliced.loc[pos,key]))
    for c in old.columns:
        if c not in key and c in look: spliced.loc[pos,c]=look[c].to_numpy()
    spliced.to_parquet(Path(out)/(s+"-spliced.parquet"))
    if s=="tilt":
        for k,g in j.reset_index().groupby("estimand"):
            w=g[~g.withheld];c=g.covered.mean();lo=float(beta_quantile(.005,max(1,g.covered.sum()),len(g)-g.covered.sum()+1));r=float(np.sqrt((w.std_error**2).mean())/w.estimate.std());print(k,"coverage %.4f, 99%% lower end %.4f (floor .9), SE ratio among the shown %.4f (margin .8 to 1.2), passes %s"%(c,lo,r,lo>=.9 and .85<r<1.15))
        return
    before=pd.read_csv(d/"properties.csv").set_index(["property","cell"]);now=m.summarize_properties(spliced).set_index(["property","cell"]);now.to_csv(Path(out)/(s+"-properties.csv"))
    cols=[c for c in before.columns if c in now and ("pass" in c or "verdict" in c or before[c].dtype==bool)];print("verdict columns",cols)
    for c in cols:
        x,y=before[c].astype(str),now[c].reindex(before.index).astype(str)
        for k in before.index[(x!=y).to_numpy()]: print("CHANGED",c,k,x[k],"->",y[k])
def run(s,k,n,out):
    m=importlib.import_module(P+STUDIES[s][0]);t=time.process_time();rows=[];failed=0
    if s=="tilt":
        real=m.tilt
        for j in range(k,m.STUDY.replicates,n):
            frame,truth=m.draw_scenario("natural_course",1000,j);fit=m.fit(frame,"natural_course");f=real(fit,("par",)).to_frame();hid=f.interval_status.eq("few_responders").to_numpy();g=f.copy()
            g.loc[hid,["std_err","ci_lower","ci_upper"]]=[0.,np.inf,-np.inf]   # an empty interval: never covers
            r=pd.DataFrame(m.tilt_rows(g,truth,scenario="natural_course",replicate=j,n=1000,initial=m.initial_estimates(fit,("par",))));r["withheld"]=[bool(h) for h,z in zip(hid,f.is_mar) if not z]
            r.loc[r.withheld,["std_error","ci_lower","ci_upper"]]=np.nan;rows.append(r)
    else:
        want=wanted(s)
        for key in keys(s,m,want)[k::n]:
            x=m._fit_replication(key,m._sample(key) if s=="mar" else m._draw(key)) if s in("mar","strata") else m._replication(key,m._draw(key))
            rows.append(pd.DataFrame(x))   # every cell of the key: the untouched ones prove that the fit is the committed one
    pd.concat(rows,ignore_index=True).to_parquet(out);print(s,k,n,"rows",sum(map(len,rows)),"CPU s",round(time.process_time()-t,1))
if __name__=="__main__":
    if sys.argv[1]=="run": run(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
    else: score(sys.argv[2],sys.argv[3],sys.argv[4:])
