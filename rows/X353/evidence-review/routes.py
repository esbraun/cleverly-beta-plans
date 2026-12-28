"""B3 and routes: the report's empty path (seed 123); a level read only by rows of observation weight 0; clusters."""
import sys; sys.argv=['x']; from laws5 import *; import traceback
def run(kind,**k):
    # the shipped path must not see the prototype's cells
    P.hz.HazardInputs.boundary_cells=P._bc if kind=="ship" else P.boundary_cells; P.use("ship" if kind=="ship" else "new"); return fit(**k)
def censor(d):
    m=(d["A1"]==1)&(d["Y1"]==0); d["C2"][m]=0; d["Y2"][m]=np.nan; d["A2"][m]=1
    for x in ("A3","C3","Y3"): d[x][m]=np.nan
a=dict(seed=123,n=2000,pw=.5,q1=.2,q0=.2,p1=.005,p0=.005,h1=.1,h0=.1,band=True)
for kind in ("ship","new"):
    r=run(kind,edit=censor,**a); print("==",kind,"followers at visit 1",int(r.data.n) if hasattr(r.data,"n") else "", "band members",sum(map(band_member,r.estimates.values())),"of",len(r.estimates),"crit",getattr(r.simultaneous,"critical_value",None) if hasattr(r,"simultaneous") else [x for x in dir(r) if "band" in x or "simul" in x][:6])
    for k,e in r.estimates.items(): print("  %-34s %.4f se %.4f %s node=%s"%(k,e.psi,e.std_error,e.support.label,e.node is not None))
    for sel in (["risk_regimen[stay @ t=2]"],["risk_regimen[stay @ t=1]","risk_regimen[stay @ t=2]"],["risk_regimen[stay @ t=1]"],None):
        try: print("  covariance",sel,np.round(np.diag(r.covariance(sel) if sel else r.covariance()),6)[:3])
        except Exception as x: print("  covariance",sel,type(x).__name__,str(x)[:90])
    try: c=r.contrast(lambda x:x[0]-x[1],["risk_regimen[stay @ t=2]","risk_regimen[never @ t=2]"]); print("  contrast ok",round(c.std_error,4))
    except Exception as x: print("  contrast",type(x).__name__,str(x)[:150])
    if kind=="new": print("  INFO",[i for i in P.INFO if i[0].startswith("risk_regimen[stay")])
