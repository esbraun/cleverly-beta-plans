"""Can the default test L sqrt(s'G+s) <= 1e-10 be reached when a feature rests on one row of tiny weight?
python tiny_weight.py [floor]: the test is sqrt(s'G+s) <= max(1e-10/L, floor). 0 is the test without a floor."""
import sys;sys.path.insert(0,"../evidence-review")
import warnings,numpy as np;warnings.simplefilter("ignore")
from multiprocessing import Pool
import hard
from cleverly.fluctuation import InitialFit
from cleverly.fluctuation.iterative import apply_logistic
from cleverly.fluctuation.submodel import Submodel
FLOOR=float(sys.argv[1]) if len(sys.argv)>1 else 1e-14
def whiten(x,b):
    a=np.sqrt(b)[:,None]*x;n=len(a);d=np.sqrt((a**2).mean(0));d=np.where(d>0,d,np.inf)
    u,s,vt=np.linalg.svd(a/d/np.sqrt(n),full_matrices=False);k=s>1e-10*s[0]
    return (vt[k].T/s[k])/d[:,None]
def solve(y,initial,sm,w,dx=1e-3,alpha=.9995,tol=1e-10,cap=20000):
    cur=initial.shrunk(alpha);H=sm.observed;n=len(y);q=cur.observed
    TA=whiten(H,w*q*(1-q));TG=whiten(H,w);L=np.sqrt(((H@TG)**2).sum(1).max())
    sc=lambda c,T:T.T@(H.T@(w*(y-c.observed))/n)
    met=lambda c:np.linalg.norm(sc(c,TG))<=max(tol/L,FLOOR)
    z=sc(cur,TA);m=np.linalg.norm(z);k=0
    while not met(cur) and k<cap and m>0 and dx>=1e-14:
        c=apply_logistic(cur,sm,dx*(TA@(z/m)),alpha);z2=sc(c,TA);m2=np.linalg.norm(z2)
        if m2>m: dx*=.5;continue
        cur,z,m,k=c,z2,m2,k+1
    return cur,met(cur),k,L
CODES=(np.eye(3),np.array([[1,50.,-1.1],[0,10,0],[0,0,3.4]]))
def one(t):
    u,s=t;y,q0,p,c,g,wt,a=hard.make("onerow",s);wt=wt.copy();wt[p[:,2]==1]=u
    o=[solve(y,InitialFit(q0,{1.:q0,0.:q0}),Submodel(c@B,{1.:p@B/g[:,None],0.:-(p@B)/(1-g)[:,None]},("a","b","c"),"effect_modification"),wt) for B in CODES]
    i=p[:,2]==1;d=abs(o[0][0].observed-o[1][0].observed)
    return u,o[0][3],[x[1] for x in o],max(x[2] for x in o),d[~i].max(),d[i].max()
if __name__=="__main__":
    US=(1,1e-3,1e-6,1e-9,1e-12)
    with Pool(4) as p: R=p.map(one,[(u,s) for u in US for s in range(20)])
    for u in US:
        r=[x for x in R if x[0]==u];print(FLOOR,u,f"L {max(x[1] for x in r):.0e} solved {sum(x[2][0] for x in r)}/{sum(x[2][1] for x in r)} of 20, steps {max(x[3] for x in r)}, recoding moves {max(x[4] for x in r):.0e}, that row {max(x[5] for x in r):.0e}")
