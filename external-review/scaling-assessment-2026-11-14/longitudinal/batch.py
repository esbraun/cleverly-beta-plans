"""Run an explicitly listed sequential batch; parent coordinator owns the heavy token."""
import argparse
import json
from run_bounded import ROOT, run

p=argparse.ArgumentParser()
p.add_argument('--cases',nargs='+',required=True)
p.add_argument('--sizes',nargs='+',type=int,required=True)
p.add_argument('--seconds',type=float,default=120)
a,extra=p.parse_known_args()
for case in a.cases:
    for n in a.sizes:
        record=run(case,n,a.seconds,extra=extra)
        with (ROOT/'results.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
        print(json.dumps(record),flush=True)
        if record['status']!='completed':break
