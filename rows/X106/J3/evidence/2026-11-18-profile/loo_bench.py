import numpy as np, time
from cleverly.longitudinal import _kernel as K
rng=np.random.default_rng(1); m=100000
x=np.sort(rng.normal(size=m)); y=rng.binomial(1,0.3,size=m).astype(float)
o=np.lexsort((y,x)); x,y=x[o],y[o]
low,high=x[0],x[-1]; width=(high-low)/(K.BINS-1)
left,lw,rw,binned=K._bin(x,y,low,width); cands=K.bandwidth_grid(x,width)
def old():
    out=[]
    for b in cands[::-1]:
        k=K._kernel(float(b),width); out.append(K._loo_error(y,left,lw,rw,K._convolve(binned,k),k))
    return out
def new():
    right=left+1; out=[]
    kernels=[K._kernel(float(b),width) for b in cands[::-1]]
    for k in kernels:
        sums=K._convolve(binned,k)
        near=k[K.BINS-1]; step=k[K.BINS]
        own_l=near*lw+step*rw; own_r=step*lw+near*rw
        fits=np.zeros(y.size)
        for bins,own,w in ((left,own_l,lw),(right,own_r,rw)):
            den=sums[0].take(bins)-own; num=sums[1].take(bins)-own*y
            safe=den>1e-300
            ratio=np.where(safe,num/np.where(safe,den,1.0),np.nan)
            fits+=w*ratio
        res=y-fits; fin=np.isfinite(res)
        if not fin.any(): out.append(float('inf')); continue
        if fin.all(): out.append(float(np.mean(res**2))); continue
        worst=float(np.max(np.abs(res[fin])))+1.0
        out.append(float(np.mean(np.where(fin,res,worst)**2)))
    return out
for f in (old,new,old,new):
    t=time.perf_counter(); r=f(); print(f.__name__, time.perf_counter()-t)
print(old()==new())
