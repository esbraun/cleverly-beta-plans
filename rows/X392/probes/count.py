"""Count committed rows on possible paths. Run after inventory. Sources in plan section 5."""
from inventory import *
import pandas as pd
from collections import Counter
from cleverly._inference_status import POINT_ESTIMAND_FLOORS
from tests.studies import few_cluster_point_estimands as few
from tests.studies import projection_thin_cells as thin
def table(f,col):
    result=Counter()
    for b in pq.ParquetFile(f).iter_batches(16384,columns=[col],use_threads=False):
        vc=b.column(0).value_counts()
        result.update(dict(zip(vc.field(0).to_pylist(),vc.field(1).to_pylist())))
    return result
def clusters(p):
    cols="cell role replicates clusters passed all_draw_ci_lower shown_draws withheld_draws".split()
    d=pd.concat([b[b.cell.str.contains("-projection_log_ratio-")] for b in pd.read_csv(p/"properties.csv",chunksize=5000,usecols=cols)])
    d["fit"]=d.cell.str.split("-").str[0]
    d["arm"]=d.cell.str.rsplit("__",n=1).str[-1]
    d=d[d.fit.map(few.mechanism)=="known"].copy()
    d["gate"]=d.apply(lambda r:r.clusters>=POINT_ESTIMAND_FLOORS[(few.family_of(r.fit),"log_crr_projection")],axis=1)
    for fit in sorted(d.fit.unique()):
        print("floor",fit,POINT_ESTIMAND_FLOORS[(few.family_of(fit),"log_crr_projection")])
    print(d.groupby(["fit","gate","arm"]).agg({"cell":"size","replicates":"sum","shown_draws":"sum","withheld_draws":"sum","passed":"sum","all_draw_ci_lower":"min"}).to_string())
    t=d[d.arm=="t_reference"]
    print("positive",len(t),t.replicates.sum(),"arm rows",len(d),d.replicates.sum(),"laws",sorted(t.cell.str.split("__").str[1].unique()))
    print("closest",t[t.gate].nsmallest(6,"all_draw_ci_lower").set_index("cell").all_draw_ci_lower.to_dict())
    a=table(p/"property-audit-rows.parquet","estimate_cell")
    audit=[v for k,v in a.items() if k in set(t.cell.str.rsplit("__",n=1).str[0])]
    m=pd.read_parquet(p/"property-moments.parquet",columns=["cell","present","withheld"])
    m=m[m.cell.isin(t.cell.str.rsplit("__",n=1).str[0])]
    print("audit cells/rows",len(audit),sum(audit),"moment blocks/present/withheld",len(m),m.present.sum(),m.withheld.sum())
    assert m.present.sum()==t.replicates.sum()
    print("other mechanisms outside repair",sorted(set(f for f,o,l,j in few.grid() if o=="projection_log_ratio" and few.mechanism(f)!="known")))
def groups(s,d):
    mod=s.runner()
    route={}
    for g in mod.GROUPS:
        known=getattr(g,"law",None) in ("trial","hetero_trial")
        for k in [g.label]+[c for names in mod.group_cells(g).values() for c in names]:
            tag=(g.scale,known)
            if k in route:assert tag==route[k]
            route[k]=tag
    result=Counter()
    for k,n in d.items():result[route.get(k,"unknown")]+=n
    print("  groups",result,"unresolved",[k for k in d if k not in route][:8])
if __name__=="__main__":
    start=time.process_time()
    for s,hits in records():
        p=s.artifacts
        name=p.name
        if not (p/"replicates.parquet").exists():
            print(name,"absent",[Path(l).name for l in skip if l.startswith(p.relative_to(root).as_posix()+"/")])
            continue
        primary=table(p/"replicates.parquet","scenario")
        d=Counter()
        for f in p.glob("property-replicates*.parquet"):d.update(table(f,"cell"))
        print(name,"primary",dict(primary),"property",len(d),sum(d.values()))
        if name in ["conditional_projection","projection_compositions","projection_evidence","score_assessment"]:groups(s,d)
        if name=="few_cluster_point_estimands":clusters(p)
        if name=="projection_thin_cells":
            by={k:n for k,n in d.items() if thin.split_name(k)[0].law.family=="ratio" and not thin.split_name(k)[0].law.estimated}
            print("  affected",by,sum(by.values()))
            print("  primary affected",{k:n for k,n in primary.items() if thin.CELLS[k].law.family=="ratio"})
            gates=pd.read_csv(p/"gates.csv")
            for r in gates[gates.cell.isin(by)].itertuples():print("  gate",r.gate,r.cell,r.value,r.ci_lower,r.ci_upper,r.limit_low,r.limit_high)
    print("cpu",time.process_time()-start)
