import json, sys, numpy as np
from tests.studies import mediation_incremental as study, _mediation_incremental_law as law
CTRL = {"S": {"g1+no_g_tilt": (0.363,0.047,0.714,-0.057,-0.196,-0.446), "b3+plug_in": (-0.641,0.809,0.131,2.275,-2.768,-0.096)}, "S0": {"g1+no_g_tilt": (0.481,0.044,0.744,-0.042,-0.347,-0.453), "b3+plug_in": (-0.389,0.526,0.013,3.270,-4.110,0.015)}}
names = [*law.block_names(), *law.effect_names()]
for path in sys.argv[1:]:
    recs = [json.loads(l) for l in open(path)]
    name = recs[0]["law"]
    tr = study.truths(name); eff = study.efficient_sds(name)
    cells = sorted({r["cell"] for r in recs})
    for cell in cells:
        ok = [r["est"] for r in recs if r["cell"] == cell and "est" in r]
        bad = sum(1 for r in recs if r["cell"] == cell and "error" in r)
        E = np.array(ok)
        lim = study.LIMITS.get(name, {}).get(cell) or CTRL.get(name, {}).get(cell)
        print(f"{name} {cell} R={len(ok)} refused={bad}")
        for j, lab in enumerate(law.effect_names()):
            k = names.index(lab)
            sd = E[:, k].std(ddof=1); oe = sd / eff[lab]
            mean = (E[:, k].mean() - tr[lab]) / sd
            l = lim[j] if lim else float("nan")
            print(f"   {lab:8s} own/eff {oe:6.3f}  limit {l:+6.2f}  pred {l/oe:+6.2f}  MC mean {mean:+6.3f} ± {2.576/np.sqrt(len(ok)):.3f}")
