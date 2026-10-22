import sys, numpy as np, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle"); sys.path.insert(0, "/tmp/claude-0/x83dbg")
import plib
from cleverly.estimators.targeting import ReductionFluctuation
for rep in range(int(sys.argv[2])):
    frame, tr = plib.cd.draw_scenario("treatment_correct", 2000, rep)
    out=[]
    for mode in ("pooled","foldwise","insample"):
        r = plib.fit(frame, sys.argv[1], mode)
        fl = list(r.repeats[0].fluctuations.values())[0] if isinstance(r.repeats[0].fluctuations, dict) else r.repeats[0].fluctuations[0]
        rf = fl.reduction
        out.append(f"{mode}: psi={r.estimates['ate'].psi:.4f} " + (f"rounds={rf.rounds} exit={rf.exit_reason}" if rf else "rf?"))
    print(rep, " | ".join(out))
