"""Re-read cached learned fits (fitted bin probabilities) under the rev 3 reading with both end rules,
and the histogram.  argv: glob patterns under cache/.  One output row per cached fit."""
import json, sys, glob
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, rread, recon
TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
import os
KEYS = os.environ.get("REREAD_KEYS", "step,second,nearest").split(",")
DONE = set()
if os.path.exists("/tmp/claude-0/fix9-plan/reread3.jsonl"):
    DONE = {(r["learner"], r["law"], r["n"], r["draw"], r["grid"]) for r in map(json.loads, open("/tmp/claude-0/fix9-plan/reread3.jsonl"))}
for pat in sys.argv[1:]:
    for f in sorted(glob.glob(f"/tmp/claude-0/fix9-plan/cache/{pat}")):
        name = f.split("/")[-1][:-4]
        learner, law, n, d, g = name.split("_")
        if (learner, law, int(n), int(d), g) in DONE:
            continue
        z = np.load(f); p, e, a, w1, w2 = z["p"], z["e"], z["a"], z["w1"], z["w2"]
        occ = np.histogram(a, e)[0] > 0
        rt = laws.r0(law, a, w1, w2); bound = TR[law][1]
        row = dict(learner=learner, law=law, n=int(n), draw=int(d), grid=g, B=int(e.size - 1))
        for key, fn in tuple((k, f) for k, f in (("step", lambda v: recon.step(p, e, v)),
                        ("second", lambda v: rread.rpoly(p, e, v, occ, end="second")),
                        ("nearest", lambda v: rread.rpoly(p, e, v, occ, end="nearest"))) if k in KEYS):
            rn = laws.ratio_from(law, fn, a)
            row[key] = round(float(np.sqrt(np.mean((rn - rt) ** 2)) / bound), 5)
        print(json.dumps(row), flush=True)
