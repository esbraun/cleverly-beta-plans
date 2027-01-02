"""Only nonstudy keys. Time both engines in cell zero and one draw per other cell."""
import warnings,time
from tests.canonical.level_means.study import one,size
warnings.simplefilter("ignore")
size()
for j in range(9):
    start=time.process_time()
    for i in range(2 if j==0 else 1):
        row=one(j,i,918268)
    print(j,"seconds",round(time.process_time()-start,4),"row",row[:4] if j==0 else row,flush=True)
