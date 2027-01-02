import json,time,sys
from tests.studies import mar_hidden as m
start=time.process_time()
for j in range(16):
    for i in range(40):
        print(json.dumps(m.one(j,i,True),default=float,separators=(",",":")),flush=True)
    print(j, round(time.process_time()-start,3),file=sys.stderr,flush=True)
