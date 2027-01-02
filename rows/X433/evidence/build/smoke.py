"""Two disjoint halves of the preflight. Never request a registered fit."""
import sys,time,csv
from tests.studies.x433 import one
start=time.process_time()
side=int(sys.argv[1])
with open(f"smoke-{side}.csv","w") as f:
    writer=csv.writer(f,lineterminator="\n")
    for j in range(7):
        for i in range(200*side,200*(side+1)):
            writer.writerows(one(j,i,True))
            if i%25==24:
                f.flush()
                print(j,i+1,round(time.process_time()-start,3),flush=True)
