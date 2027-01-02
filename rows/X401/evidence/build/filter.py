"""Paired Google check of the existing hard panel filter. No study registration."""
import json
import sys
import time
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "probes"))
from both import panel
from check import SDR, fit

def run(indices, smoke=False):
    warnings.simplefilter("ignore")
    start=time.process_time()
    rows=[]
    for i in indices:
        d=panel(i)
        if not smoke and (d.Y2[d.B==1].sum() or d.A[d.B==1].nunique()!=2):
            continue
        r=fit(d,SDR)
        e=r.estimates["msm_regimen[a]"]
        rows.append([i,e.psi,e.variance,*e.plugin_interval,e.supplies_inference,
                     e.supplies_inference and bool(e.ci[0]<=.0432<=e.ci[1]),
                     sum(x.supplies_inference for x in r.estimates.values())])
    print(json.dumps(rows))
    print('CPU seconds',time.process_time()-start,file=sys.stderr)
if sys.argv[1]=='smoke':
    run([94010000,94010001,94010002], smoke=True)
elif sys.argv[1]=='compare':
    def read(tree):
        return sorted(row for i in range(10) for row in json.loads(Path(f'{tree}-{i}.json').read_text()))
    a,b=read('base'),read('build')
    assert len(a)==len(b)==len(set(x[0] for x in a))==105
    assert all(x[:5]==y[:5] for x,y in zip(a,b,strict=True))
    assert sum(x[5] for x in a)==105 and sum(x[6] for x in a)==29
    assert sum(y[7] for y in b)==0
    print('Paired 105 exposures, BASE 29 covered, build zero shown')
else:
    shard=int(sys.argv[1])
    assert 0<=shard<10
    run(range(200+shard,3200,10))
