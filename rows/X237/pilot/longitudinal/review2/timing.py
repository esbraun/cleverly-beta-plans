"""CPU seconds of one fit at four study cells at the limit."""
import sys, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import law
for nm, c in {"cell 2": dict(name="a", n=16000, p=75, K=2), "cell 4": dict(name="b", n=16000, p=12, q=12, K=3, conf=.3, mech="logit"), "cell 3": dict(name="c", n=4000, p=9, q=9, K=2, conf=.3, mech="logit"), "cell 24": dict(name="d", n=2000, p=3, K=2)}.items():
    t = time.process_time(); r = [law.one((c, i)) for i in range(4)]; print(nm, round((time.process_time() - t) / 4, 2), "s", r[0].get("fail") or "", flush=True)
