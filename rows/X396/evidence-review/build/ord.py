import sys,json,warnings; warnings.filterwarnings("ignore"); import numpy as np
from tests.studies import policy_difference_interval as S
j,law,a,b=map(int,sys.argv[1:5]); import time; t=time.time()
for i in range(a,b):
    if time.time()-t>100: break
    for r in S.read(S.fresh(np.random.default_rng([992,i,j,law]),j,law),j,law): print(json.dumps([j,law,i,r["key"],r["stage"],r["point"],r["built"]["se"],r["built"]["hit"],r["main"]["hit"],max(r["additions"])>0,r["reason"][:40]]))
