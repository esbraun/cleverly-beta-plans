"""Readers of a g-formula fit whose plans hold a tilt and no policy."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "X439", "review"))
from three import *
import traceback
dd=d.iloc[:1500]
def go(c,**k):
    r=c({"TTT":DynamicRegimen("TTT",(T,S,T))},random_state=1,simultaneous=False,**k).fit(dd,**roles)
    for nm,f in (("support",lambda:r.diagnostics.support().to_frame()),("run_all",r.diagnostics.run_all),("assess",r.assess),("summary",r.summary),("plot",r.plot),("influence",r.diagnostics.influence)):
        try: y=f(); print(c.__name__,nm,"ok"); 
        except Exception as e: print(c.__name__,nm,type(e).__name__,str(e)[:160]); continue
        if nm=="support": print(y.to_string())
        if nm in("assess","run_all"): print("\n".join(l for l in str(y).splitlines() if "upport" in l or "rror" in l or "verlap" in l)[:900])

go(ParametricGFormula,n_draws=20)
