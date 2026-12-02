import json, sys, numpy as np
from tests.studies import mediation_incremental as study, _mediation_incremental_law as law
for path in sys.argv[1:]:
    recs=[json.loads(l) for l in open(path)]
    if not recs: continue
    n=recs[0]["n"]; tr=study.truths("S"); eff=study.efficient_sds("S", n)
    print(f"n={n} R={len(recs)}")
    for cell in ("q1","q2"):
        for lab in law.effect_names():
            pairs=[(r["est"][cell][lab], r["est"]["truth"][lab]) for r in recs if cell in r["est"] and "truth" in r["est"]]
            a=np.array(pairs); own=a[:,0].std(ddof=1); d=a[:,0]-a[:,1]
            print(f"  {cell} {lab:20s} diff/own {d.mean()/own:+.3f} ± {2.576*d.std(ddof=1)/np.sqrt(len(d))/own:.3f}   diff/eff {d.mean()/eff[lab]:+.3f}  abs {d.mean():+.5f}")
