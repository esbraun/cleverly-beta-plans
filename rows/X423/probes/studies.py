"""Static inventory only. No fitting or registered keys."""
from tests.studies.evidence.registry import registered,property_record_files
from pathlib import Path
import csv,re
from functools import cache
@cache
def scan(p):
    import ast
    engine=weight=False
    for n in ast.walk(ast.parse(p.read_text())):
        if isinstance(n,ast.Call):
            f=ast.unparse(n.func).split(".")[-1]
            engine |= bool(re.fullmatch("DRTMLE(Method)?|DirectRiesz|AnalyticRepresenter|RieszTMLE(Method)?|linear_drtmle|solve_with_reduction|solve_projection_once",f))
            if f in "fit refit PointTreatment LongitudinalTreatment from_frame from_arrays columns container".split():
                weight |= any(k.arg in ("weights","replicate_variance","two_phase") for k in n.keywords)
        if isinstance(n,ast.Constant) and isinstance(n.value,str):
            engine |= n.value in ("drtmle","riesz_tmle")
        if isinstance(n,ast.Dict):
            weight |= any(isinstance(k,ast.Constant) and k.value in ("weights","replicate_variance","two_phase") for k in n.keys)
    return engine,weight
def count(p):
    if not p.exists():
        return 0
    with p.open(newline="") as f:
        return sum(1 for _ in csv.DictReader(f))
totals=[[0]*5 for _ in range(3)]
root=Path("tmle")
for r in registered():
    folder=root/"tests/canonical"/r.artifacts.name
    paths=[root/m for m in r.modules if m.startswith("tests/") and m.endswith(".py") and "/evidence/" not in m]
    engine=any(scan(p)[0] for p in paths)
    weights=[p.name for p in paths if scan(p)[1]]
    hit=int(engine)+int(engine and bool(weights))
    missing=[x for x in property_record_files(r) if not (folder/x).exists()]
    row=[1,count(folder/"summary.csv"),count(folder/"properties.csv"),len(missing),int(not (folder/"replicates.parquet").exists())]
    print(hit,r.slug,*row[1:],",".join(missing),",".join(weights) if hit else "")
    for j in range(hit+1):
        totals[j]=[a+b for a,b in zip(totals[j],row)]
print(totals)
