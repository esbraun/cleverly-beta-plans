"""Every sweep kind's estimates, statuses, labels and summary, hashed: base against the tried fix."""
import sys, json, warnings, hashlib
warnings.simplefilter("ignore"); sys.path.insert(0, sys.argv[3])
import numpy as np
import tests.unit._capability_sweep_support as S
i, m = int(sys.argv[1]), int(sys.argv[2])
out = open(f"./{sys.argv[4]}_{i}.jsonl", "w")
def h(b): return hashlib.sha256(b).hexdigest()[:16]
for kind in list(S.KINDS)[i::m]:
    rec = {"kind": kind}
    try:
        r = S.KINDS[kind].fit()
        est = getattr(r, "estimates", None)
        if isinstance(est, dict) or hasattr(est, "items"):
            for k, e in est.items():
                rec[k] = [float(e.psi).hex(), float(getattr(e, "variance", 0) or 0).hex(), str(e.inference), str(getattr(e.support, "label", e.support)),
                          h(np.asarray(e.influence_curve, float).tobytes()) if getattr(e, "influence_curve", None) is not None else None]
        try: rec["summary"] = h(str(r.summary()).encode())
        except Exception as x: rec["summary"] = type(x).__name__
    except Exception as x: rec["error"] = f"{type(x).__name__}: {x}"[:200]
    out.write(json.dumps(rec) + "\n"); out.flush()
