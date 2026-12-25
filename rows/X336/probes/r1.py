import sys; sys.path.insert(0,"/tmp/x336")
from law import *
print(TRUE)
def show(t,fn):
    try: e=fn()
    except Exception as x: print("==",t,"RAISED",type(x).__name__,str(x)[:200]); return
    print("==",t)
    for n,x in e.items():
        print(f"  {n:34s} {x.psi:7.3f} se={np.sqrt(x.variance):.3f} {x.inference} df={x.reference_df} show={x.supplies_inference}")
for k in (0,):
    f=frame(1,k=k)
    for rep in ():
        for sc in ("difference","log_ratio"): show(f"assess rep={rep} {sc} k={k}",lambda:assess(f,rep=rep,scale=sc))
    for rep,cl,extra,t in ((None,None,{},"plain"),(1,None,{},"rep lin"),(1,None,dict(replicate_variance="refit"),"rep refit"),(1,None,dict(replicate_variance="refit",cross_fit=True),"rep refit cf"),(None,1,dict(cluster_variance="jackknife",cross_fit=True),"cluster jack"),(None,1,{},"cluster")):
        show(f"proj {t} k={k}",lambda:effect(f,rep,cl).estimate(**(L|extra)).estimates)
