"""Local smoke from a dirty worktree. No declared shard or registered draw."""
from tests.studies import x441 as s
import time
from pathlib import Path
import pickle
for index in range(1,9):
    rows=[]
    for j in range(7):
        for i in (index-1,index+7):
            t=s.task(j,i,True)
            start=time.process_time()
            value=s.fit(t,None)
            print(index,j,i,len(value),time.process_time()-start,flush=True)
            rows.append((t,value,None))
    Path(f"../smoke{index}").write_bytes(pickle.dumps(rows))
