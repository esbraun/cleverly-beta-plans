import json, time
from run_bounded import run, ROOT
cases=[('ep',1000000,45),('point_iptw',1000000,45),('point_drtmle',1000000,60),
       ('conditional',1000000,90),('variable_importance',100000,30),('variable_importance',1000000,60),
       ('point_ctmle',1000000,120),('atmle',300000,120)]
started=time.perf_counter()
for case,n,seconds in cases:
    remaining=350-(time.perf_counter()-started)
    if remaining<25:
        print(json.dumps({'batch_paused_before':case,'n':n}),flush=True);break
    if case=='atmle' and remaining<120:
        result={'case':case,'n':n,'status':'budget_stop','scientific_call_attempted':False,'reason':'less than 120 seconds remain in scheduler token'}
        with (ROOT/'results.jsonl').open('a') as f:f.write(json.dumps(result)+'\n')
        print(json.dumps(result),flush=True);break
    seconds=min(seconds,remaining)
    result=run(case,n,seconds)
    with (ROOT/'results.jsonl').open('a') as f:f.write(json.dumps(result)+'\n')
    print(json.dumps(result),flush=True)
