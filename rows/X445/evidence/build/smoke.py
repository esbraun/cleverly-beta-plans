from time import process_time
from tests.studies import mar_linear as study
from tests.studies.evidence import reading, shards
start=process_time()
for j in range(len(study.ROLES)):
    t=study.task(j,0,True)
    assert shards.decode(t.request)['coordinates'][0]==study.SMOKE!=study.ROOT
    before=process_time()
    frame=study.fit(t,None)
    for r in reading.records(frame):
        study.validate(r)
    print(j, len(frame), round(process_time()-before,4),flush=True)
print('seconds',process_time()-start)
