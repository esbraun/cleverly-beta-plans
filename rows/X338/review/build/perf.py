exec(open("base_defs.py").read())
import time,resource,itertools
P={"".join(map(str,p)):p for p in itertools.product((0,1),repeat=3)}
def ds(l,h,w): 
    p=P[str(l)]; o=np.ones(len(w)); return np.column_stack([o,*(o*x for x in p),w.W,*(w.W*x for x in p),w.W**2,o*sum(p)**2])
M=MSM(design=ds,terms=tuple("abcdefghij"),design_kind="known")
a=time.time(); f=go(LTMLE,40000,False,"auto",2,1,P,M); print(cleverly.__file__ if "cleverly" in globals() else "", "sec",round(time.time()-a,1),"MB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
