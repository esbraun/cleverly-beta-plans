from show import *
from show import _mar_fit
from time import process_time
warnings.simplefilter('ignore')
for j in range(4):
    start=process_time()
    counts=[]
    for i in range(120):
        f=_mar_fit(data(j,i)[0])
        a=hand(f,[.5,.5])
        counts.append([bool(a._inherited_flag),bool(a._added),a.supplies_inference,bool(f['ey1']._added)])
    print(j,np.sum(counts,0),round(process_time()-start,2),flush=True)
