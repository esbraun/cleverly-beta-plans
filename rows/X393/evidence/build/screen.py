"""Section 5 inventory and adjacent property draws. Run BASE first."""
import csv
import hashlib
import json
import re
import time
import warnings
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from cleverly.longitudinal import LTMLE
from tests.studies.evidence.registry import registered

start=time.process_time()
near={"few_cluster_floor_tmle","few_cluster_floor_ltmle","replicate_weight_ltmle","survival_node_bounds"}
cache={}
totals=Counter()
def flags(path):
    if path not in cache:
        cache[path]=set(re.findall(r"\b(?:node_bounds|cluster_variance|replicate_variance|fit_warnings)\b",path.read_text(encoding="utf8")))
    return cache[path]
def read(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        yield from csv.DictReader(stream)

studies=registered()
print("registered",len(studies))
for study in studies:
    directory=study.artifacts
    manifest=directory/"manifest.json"
    sources=set(json.loads(manifest.read_text(encoding="utf8")).get("study_module_sha256",{})) if manifest.exists() else set()
    sources.update(x.replace(".","/")+".py" for x in (study.runner_module,study.properties_module) if x)
    tags=set().union(*(flags(Path(k)) for k in sources if k.startswith("tests/studies/") and k.endswith(".py")))
    assert not ("node_bounds" in tags and tags.intersection({"cluster_variance","replicate_variance"})),study.name
    if directory.name in near:
        study.runner()
        study.properties()
    counts=[]
    for kind in ("summary","properties"):
        n=0
        for row in read(directory/(kind+".csv")):
            n+=1
            if directory.name in near:
                key=row.get("cell") or "|".join(row.get(k,"") for k in ("implementation","scenario","estimand"))
                print("cell",directory.name,kind,key)
        counts.append(n)
        totals[kind]+=n
    print("inventory",study.name,*counts,",".join(sorted(tags)) or "-")
print(totals,"inventory CPU",time.process_time()-start,flush=True)

from tests.studies import few_cluster_floor_tmle as a, few_cluster_floor_ltmle as b
from tests.studies import replicate_weight_ltmle as r, survival_node_bounds_properties as h

base=Path.cwd().name=="base"
folder=Path(__file__).parent
expected=[] if base else json.loads((folder/"smoke-base.json").read_text())
runs=[]
original=LTMLE.refit
def test(name,fn,number):
    calls=[]
    def capture(self,*args,**kw):
        x=original(self,*args,**kw)
        assert not any(d.replay_recipe.node_bounds for d in x.repeats),name
        calls.append([(e.name,e.psi,e.inference) for e in x.values()])
        return x
    with warnings.catch_warnings(),patch.object(LTMLE,"refit",capture):
        warnings.simplefilter("ignore")
        result=fn()
    assert len(calls)==number,(name,len(calls),number)
    if not isinstance(result,list):
        result=[(e.name,e.psi,e.inference,e.support.label,(e.std_error,e.ci) if e.supplies_inference else None) for e in (result,)]
    assert result
    digest=hashlib.sha256(json.dumps([calls,result],default=str).encode()).hexdigest()
    row=[name,len(calls),digest]
    if not base:
        assert row==expected[len(runs)],(row,expected[len(runs)])
    runs.append(row)
    print("draw",name,len(calls),digest,flush=True)
for m in (a,b,r):
    for v in read(m.STUDY.artifact("properties.csv")):
        key=v["cell"]
        match=re.fullmatch(r"(ltmle_\w+?)__(\w+)__j(\d+)__cluster_jackknife",key)
        if match:
            fit,law,num=match.groups()
            j=int(num)
            def one():
                frame=m.draw(law,j,m.draw_seed(law,j,0))
                if m is a:
                    return m.jackknife_estimate(fit,frame,j)
                return m.fit_estimate(frame[0],j,cluster_variance="jackknife")
            test(key,one,j)
        if m is r and key.startswith("L31__refit_"):
            test(key,lambda:r.fit_rows("L31",0,key.split("__")[1],
                 r.draw(r.CELLS["L31"],r.draw_seed("L31",0)),budget=1),32 if key.endswith("brr") else 62)
for k in h._payloads(1):
    test(",".join(h.cells_of(k)),lambda:h._fit_key(k,h._draw(k)),0)
assert base or len(expected)==len(runs)
(folder/("smoke-"+Path.cwd().name+".json")).write_text(json.dumps(runs,indent=1)+"\n",newline="\n")
print(len(runs),"draws",sum(row[1] for row in runs),"refits, no resolved bounds. CPU",time.process_time()-start)

