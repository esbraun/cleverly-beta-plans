from check import *
from time import process_time
start = process_time()
for i in range(12):
    d = L.frame(300, seed=[372889013,89,i,11,7])
    d.W = (d.W > .7).astype(float)
    pair = []
    for s in (0,1):
        r,e,f,w = run(d,s,step_size=.02)
        pair.append((e.psi,e.plugin_std_error,f.n_iter,f.converged))
        if i == 0:
            print(s,pair[-1],e.ci,e.support.label,w,flush=True)
    a,b = pair
    print(i,a[2],b[2],int(a[3]),int(b[3]),'%.3g'%(abs(a[0]-b[0])/a[1]),flush=True)
print('CPU',round(process_time()-start,2))
