"""K2d survival C-TMLE check (asked by the X106 lead, 2026-11-20): J2's ``survival_ctmle`` cell
(J2g ``bitcells.py``, n = 10,000) on one arm; prints psi and an influence-curve scale per estimate as JSON.

usage: PYTHONPATH=<arm>/src python survival_check.py ARM_ROOT   (threads 1, cwd /tmp)
"""
import json, math, sys
from pathlib import Path

BITCELLS = Path(__file__).resolve().parents[3] / "J2" / "evidence" / "2026-11-19-j2g" / "bitcells.py"
source = BITCELLS.read_text()
source = source[: source.index('if rest == ["selftest"]:')]
sys.argv = [str(BITCELLS), sys.argv[1], "/dev/null"]
scope: dict = {"__name__": "bitcells", "__file__": str(BITCELLS)}
exec(compile(source, str(BITCELLS), "exec"), scope)
import warnings
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    result = scope["c_survival_ctmle"](scope["N"])
out = {"head": scope["HEAD"], "estimates": {}}
for name, est in result.estimates.items():
    # SurvivalCTMLE refuses a standard error (greedy selection), so the scale for tier two is
    # the influence-curve standard deviation over sqrt(n), the SE the curve would give.
    import numpy as np
    ic = np.asarray(est.influence_curve, dtype=float)
    out["estimates"][str(name)] = {"psi": float(est.psi), "ic_scale": float(ic.std() / math.sqrt(ic.size)),
                                   "ic_sha": __import__("hashlib").sha256(ic.tobytes()).hexdigest()[:12]}
print(json.dumps(out))
