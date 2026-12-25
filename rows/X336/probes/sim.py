"""usage: sim.py <case> ; coverage by estimate. Uses 4 procs total."""
import os; os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
import sys; sys.path.insert(0,"/tmp/x336")
from law import *
from multiprocessing import Pool
CASES={ # k untreated of m rows at S=1, rep, kind, cross_fit
 "a0":(0,1000,None,"assess"),"a1":(1,1000,None,"assess"),"a2":(2,1000,None,"assess"),"a3":(3,1000,None,"assess"),
 "p1":(1,1000,None,"proj"),"p3":(3,1000,None,"proj"),
 "a0r":(0,1000,1,"assess"),"p0r":(0,1000,1,"proj"),"a1r":(1,1000,1,"assess"),"p1r":(1,1000,1,"proj"),
 "a500":(500,1000,None,"assess"),"a500r":(500,1000,1,"assess")}
ATE=.5*(T0+T1); RD=.5-2*.5*T1+ATE**2
def one(x):
    c,seed=x; k,m,rep,kind=CASES[c]; f=frame(1000+seed,k=k,m=m,Jk=bool(rep))
    try:
        e=assess(f,rep) if kind=="assess" else effect(f,rep).estimate(**L).estimates
    except Exception as x: return [(c,type(x).__name__,0,0,0,0,"-")]
    top=(f.S==1)&(f.A==0); const=f.Y[top].nunique()==1
    out=[]
    for n,v in e.items():
        truth=RD if n=="risk_difference" else TRUE[n.split("[")[1][:-1]]
        se=np.sqrt(v.variance); lo,hi=(v.ci if v.supplies_inference else (np.nan,np.nan))
        out.append((c,n,v.psi-truth,se,v.supplies_inference,lo<=truth<=hi,const))
    return out
if __name__=="__main__":
    R=int(sys.argv[1]); cs=sys.argv[2:] or list(CASES)
    with Pool(4) as p: rows=sum(p.imap_unordered(one,[(c,s) for c in cs for s in range(R)],8),[])
    d=pd.DataFrame(rows,columns="case est err se shown cov const".split())
    d.to_csv("/tmp/x336/sim_"+"_".join(cs)[:40]+".csv",index=False)
    g=d.groupby(["case","est","const"]).agg(n=("err","size"),bias=("err","mean"),sd=("err","std"),se=("se","mean"),shown=("shown","sum"),cov=("cov","sum")); g["cov|shown"]=g["cov"]/g.shown
    print(g.round(3).to_string())
