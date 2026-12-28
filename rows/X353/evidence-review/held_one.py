"""M3: all treated have the event at visit 1. Cells recorded for later horizons with proto4's empty-path test (no mass asked) and with positive mass asked."""
import sys; sys.argv=['x']; from laws5 import *
def edit(d):
    m=d["A1"]==1; d["Y1"][m]=1; d["C1"][m]=1
    for x in ("A2","C2","Y2","A3","C3","Y3"): d[x][m]=np.nan
for z in (True,False):
    P.ZEROMASS=z; r=fit(123,2000,.5,.2,.2,.005,.005,.1,.1,edit=edit); print("zero mass recorded" if z else "positive mass asked")
    for i in P.INFO:
        if i[0].startswith("risk"): print("  %s node %d followers %d rows %d reach %.4f mass %.4f"%i)
    print("  se",[repr(float(r.estimates[f"risk_regimen[stay @ t={t}]"].std_error)) for t in (1,2,3)])
