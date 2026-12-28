"""Which df floor marks the laws where the new rule misses: laws of signal.py's kind, from .75 expected events up."""
import sys;sys.path.insert(0,".")
import numpy as np,pandas as pd,itertools
from signal_law import draw
from multiprocessing import Pool
F=(10,15,20,25,30)
def one(a):
    D=draw(*a);o=dict(zip("n pw g qo q1 q0".split(),a));n,pw,g,qo,q1,q0=a[:6]
    o.update(ev=min(n*pw*g*q1,n*pw*(1-g)*q0),new=1-D.skew_t.mean(),mover=1-D.mover.mean(),wald=1-D.wald.mean(),df=D.nu.median(),r=D.r.median())
    for f in F: u=D.nu>=f;o[f"flag{f}"]=1-u.mean();o[f"in{f}"]=(D.skew_t&u).mean()
    return o
if __name__=="__main__":
    J=[];s=10
    for n,pw,g,qo,q1,q0 in itertools.product((1000,4000,20000),(.02,.05,.1,.2),(.3,.5,.7),(.05,.2,.4),(.01,.02,.05,.1,.2,.4),(.01,.02,.05,.1,.2,.4)):
        if min(n*pw*g*q1,n*pw*(1-g)*q0)<.75: continue
        s+=1;J.append((n,pw,g,qo,q1,q0,10000,s))
    with Pool(4) as P:D=pd.DataFrame(P.map(one,J,chunksize=8))
    D=D[D.r>.3];print(len(D),"laws, r>.3")
    print(D.groupby(pd.cut(D.ev,[0,1.5,3,5,8,12,1e9])).agg(n=("r","size"),new=("new","min"),new93=("new",lambda x:(x<.93).sum()),mover=("mover","min"),mover93=("mover",lambda x:(x<.93).sum()),df=("df","median"),**{f"flag{f}":(f"flag{f}","median") for f in F}).round(3).to_string())
    B=D[D.new<.93];G=D[D.new>=.93]
    for f in F:
        q=D[D[f"flag{f}"]<.5];print("floor",f,"| laws under .93:",len(B),"mostly unmarked:",(B[f"flag{f}"]<.5).sum(),"| lowest coverage where most fits are unmarked",round(q.new.min(),3),"| unmarked misses, largest share of fits",round(D[f"in{f}"].max(),3),"| laws at .93 or more, mostly marked:",(G[f"flag{f}"]>=.5).sum(),"of",len(G))
