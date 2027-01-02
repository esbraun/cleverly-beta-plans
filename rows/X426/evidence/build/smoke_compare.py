"""Compare smoke streams only. Never invoke run or merge."""
from tests.studies import mar_hidden as study
import numpy as np
import sys,time
t=time.process_time()
rows=[row for j in range(len(study.cells)) for i in range(6) for row in study.one(j,i,True)]
print("smoke",len(rows),"CPU seconds",time.process_time()-t)
name=sys.argv[1]
numbers=np.array([row[:10]+row[13:15] for row in rows],float)
labels=np.array([list(map(str,row[10:13]+row[15:])) for row in rows])
np.save(name+"-smoke.npy",numbers)
np.save(name+"-labels.npy",labels)
if name=="after":
    old=np.load("before-smoke.npy")
    np.testing.assert_allclose(numbers,old,rtol=1e-11,atol=1e-11)
    np.testing.assert_array_equal(labels,np.load("before-labels.npy"))
    print("max scaled",np.max(abs(numbers-old)/(1+abs(old))),"labels identical")
