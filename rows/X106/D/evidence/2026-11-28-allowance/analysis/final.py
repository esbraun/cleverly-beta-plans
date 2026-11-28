"""Read the sealed final set against the frozen constants (frozen.json); rev 3.2 rule."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from freeze import FLOOR, MARGIN, prediction, records
frozen = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "frozen.json")))
ok = True
for kind, c, v, s in sorted(records(include_final=True), key=lambda r: r[3]):
    if not s.startswith("h") or s.startswith("heldout"):
        continue
    f = frozen[c.estimator]; p = prediction(c, f["fixed"], f["slope"]) / v
    fl = MARGIN if kind == "traced" else FLOOR
    flag = "FAIL" if p < fl else ("OVER" if kind == "traced" and p > frozen["learner_factor"] else "")
    ok &= flag == ""
    print("%-6s %-38s %.3f %s" % (kind, s, p, flag))
print("PASS" if ok else "FAIL")
