"""Run one property draw per adjacent fit cell, retaining only counts."""
from pathlib import Path
import time,warnings,csv,re,json
from tests.studies import few_cluster_floor_tmle as a, few_cluster_floor_ltmle as b
from tests.studies import replicate_weight_ltmle as r, survival_node_bounds_properties as h
import trial3
warnings.simplefilter("ignore")
real=trial3.mark
def count(x):
    calls.append(any(d.replay_recipe.node_bounds for d in x.repeats))
    mark=real(x)
    if mark: hits.append(mark)
    return mark
trial3.mark=count
trial3.install()
path=Path(__file__).with_suffix(".txt")
runs=[json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
def test(name,fn):
    if any(row[0]==name for row in runs): return
    global calls,hits
    calls,hits=[],[]
    start=time.process_time()
    fn()
    row=[name,len(calls),sum(calls),len(hits),round(time.process_time()-start,4)]
    with path.open("a",newline="\n") as f: print(json.dumps(row),file=f)
    runs.append(row)
for m in (a,b,r):
    with m.STUDY.artifact("properties.csv").open() as f:
        for v in csv.DictReader(f):
            key=v["cell"]
            match=re.fullmatch(r"(ltmle_\w+?)__(\w+)__j(\d+)__cluster_jackknife",key)
            if match:
                fit,law,num=match.groups()
                j=int(num)
                def one():
                    frame=m.draw(law,j,m.draw_seed(law,j,0))
                    if m is a: m.jackknife_estimate(fit,frame,j)
                    else: m.fit_estimate(frame[0],j,cluster_variance="jackknife")
                test(key,one)
            if m is r and key.startswith("L31__refit_"):
                test(key,lambda:r.fit_rows("L31",0,key.split("__")[1],
                     r.draw(r.CELLS["L31"],r.draw_seed("L31",0)),budget=1))
for k in h._payloads(1):
    test(",".join(h.cells_of(k)),lambda:h._fit_key(k,h._draw(k)))
print(len(runs),[round(sum(v[i] for v in runs),4) for i in range(1,5)])
