from common import *
import traceback
orig=CTMLE._selection_partition
seen=[]
def trace(self,data,seed):
 f=orig(self,data,seed)
 seen.append(tuple(f.assignment))
 print(seed,seen.index(seen[-1]),[e.name for e in traceback.extract_stack(limit=12)[:-1]])
 return f
CTMLE._selection_partition=trace
fit(cls=CTMLE,selection_folds=5,random_state=None,patience=2)
