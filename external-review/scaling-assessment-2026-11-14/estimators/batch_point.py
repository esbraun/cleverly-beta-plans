import json, time
from run_bounded import run, ROOT
cases=[('point_tmle',100000,90),('point_tmle',300000,90),('point_tmle',1000000,120),
       ('point_ctmle',100000,90),('point_drtmle',100000,90),
       ('point_iptw',100000,90),('ep',100000,90),('conditional',100000,90),('atmle',100000,90),('variable_importance',1000,30),
       ('continuous',1000,60),('continuous_preflight',100000,30),('continuous_preflight',1000000,30)]
started=time.perf_counter()
for case,n,seconds in cases:
    remaining=290-(time.perf_counter()-started)
    if remaining<20:
        print(json.dumps({'batch_paused_before':case,'n':n}),flush=True);break
    seconds=min(seconds,remaining)
    result=run(case,n,seconds)
    with (ROOT/'results.jsonl').open('a') as f:f.write(json.dumps(result)+'\n')
    print(json.dumps(result),flush=True)
