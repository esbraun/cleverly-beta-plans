"""Count committed score readings. Smoke on actual property IDs, no regeneration."""
from collections import Counter
from pathlib import Path
import re, time, warnings
import pyarrow.parquet as pq
from unit import np,ec,trial,base,cal
from tests.studies.evidence.registry import registered
from tests.studies import (score_assessment_properties as sa,
    score_assessment_compositions_properties as comp, conditional_projection_properties as cp,
    replicate_thin_projections as rt, working_model_few_events as few)

warnings.simplefilter("ignore")
pat=re.compile(r"\b(?:_assess_score_with_fit|assess_score|score_assessment)\(")
hits={p.stem.removesuffix("_law") for p in Path("tmle/tests/studies").rglob("*.py")
      if pat.search(p.read_text(encoding="utf-8"))}
filters={"score_assessment":("",), "score_assessment_compositions":("",),
         "conditional_projection":("assess_score_2k",),
         "replicate_thin_projections":("score_brr",),
         "working_model_few_events":("score_slope","score_spread")}
registry=registered()
print(len(registry),sorted(hits))
def group_of(key,cell):
    if key=="score_assessment":
        for group in sa.study.GROUPS:
            if any(cell in cells for cells in sa.study.group_cells(group).values()):
                return group.label
    if key=="score_assessment_compositions":
        return next(g.label for g in comp.study.GROUPS if cell.startswith(g.label))
    return next(x for x in filters[key] if cell.startswith(x))
samples=[]
for study in registry:
    key=study.artifacts.name
    if key not in filters: continue
    rows=Counter()
    ids={}
    primary=Counter()
    for path in study.artifacts.glob("*replicates*.parquet"):
        prop=path.name.startswith("property")
        for batch in pq.ParquetFile(path).iter_batches(16384,use_threads=False,
                    columns=["cell","replicate"] if prop else ["scenario","implementation"]):
            x,y=batch.columns
            for c,i in zip(x.to_pylist(),y.to_pylist()):
                if not c.startswith(filters[key]): continue
                if prop:
                    if c.startswith("untargeted_"): continue
                    rows[c]+=1
                    ids.setdefault(c,i)
                else: primary[c,i]+=1
    groups=Counter()
    representatives={}
    for cell,count in rows.items():
        g=group_of(key,cell)
        groups[g]+=count
        representatives.setdefault(g,ids[cell])
    print(key,len(rows),sum(rows.values()),groups,primary,flush=True)
    samples.extend((key,g,i) for g,i in representatives.items())

def fit(key,g,i):
    if key=="score_assessment":
        return sa.study.fit_group(sa.study.GROUP_BY_LABEL[g],sa._draw(g,i)[0],random_state=i)
    if key=="score_assessment_compositions":
        return comp.study.assess(comp.study.GROUP_BY_LABEL[g],comp._draw(g,i,"property")[0],
                                 comp.fold_seed(g,i))
    if key=="conditional_projection":
        return cp.study._fit(cp.study.GROUP_BY_LABEL[g],cp._draw(g,i)[0],i)
    src=rt if key=="replicate_thin_projections" else few
    law=src.CELLS[g].law
    return src.laws.fit(law,src.laws.draw(law,src.sample_rng(g,i,0)))

def smoke(key,g,i):
    def paired(*args,**kw):
        start=time.process_time()
        old=base(*args,**kw)
        elapsed=time.process_time()-start
        start=time.process_time()
        r=trial(*args,**kw)
        b=cal(*args,**kw) if kw["scale"]=="log_ratio" else r
        extra=time.process_time()-start
        pairs=[(e,h if k.startswith("calibration") else p) for (_,k,e),(_,_,h),(_,_,p)
               in zip(old.rows(),b.rows(),r.rows(),strict=True)]
        diff=np.array([[abs(e.psi-h.psi),abs(e.plugin_std_error-h.plugin_std_error),
                        np.max(abs(e.influence_curve-h.influence_curve))] for e,h in pairs])
        print(g,i,"max",diff.max(axis=0),"changed point or SE",
              np.any(diff[:,:2]>0,axis=1).sum(),len(pairs),"CPU",elapsed,extra,flush=True)
        return old
    ec.score_assessment=paired
    try: fit(key,g,i)
    finally: ec.score_assessment=base
for key,g,i in samples:
    try: smoke(key,g,i)
    except Exception as err: print("incomplete",key,g,i,type(err).__name__,str(err)[:100])
