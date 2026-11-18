import numpy as np
BINS=401
rng=np.random.default_rng(1); bad=0
for trial in range(300):
    m=int(rng.integers(20,5000)); x=np.sort([rng.normal(size=m), np.round(rng.normal(size=m),1), np.r_[np.zeros(m-3), rng.normal(size=3)]][trial%3])
    y=rng.normal(size=m)*10**rng.uniform(-8,8,size=m)
    if trial%7==0: y[::5]=np.nan
    low,high=x[0],x[-1]
    if high<=low: continue
    width=(high-low)/(BINS-1); pos=(x-low)/width
    left=np.clip(np.floor(pos).astype(np.intp),0,BINS-2); rw=np.clip(pos-left,0,1); lw=1-rw
    c=np.zeros(BINS); s=np.zeros(BINS)
    np.add.at(c,left,lw); np.add.at(c,left+1,rw); np.add.at(s,left,lw*y); np.add.at(s,left+1,rw*y)
    both=np.concatenate([left,left+1])
    c2=np.bincount(both,weights=np.concatenate([lw,rw]),minlength=BINS); s2=np.bincount(both,weights=np.concatenate([lw*y,rw*y]),minlength=BINS)
    bad+= not (c.tobytes()==c2.tobytes() and s.tobytes()==s2.tobytes())
print("mismatches",bad, np.__version__)
