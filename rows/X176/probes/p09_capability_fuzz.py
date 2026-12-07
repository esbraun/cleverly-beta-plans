"""X176 probe p09: the four X176 operations on every composition the X145 fuzzer fits (C4, C5).

Reuses harness.fuzzer's cases, estimands, methods and learners (L0, n = 600), with option sets
"default" and (continuous outcomes) "q_bounds". On each fitted result it reads the sensitivity
facade's capability row of each operation, then calls the free function
(cleverly.sensitivity.evalue / marginal_sensitivity_bounds / missingness_tilt / tipping_gamma)
and the facade method, and records: ok, refused (a CleverlyError, with reason) or crash.
A row that reads available while the call refuses or crashes, or unavailable while the call
answers, is a capability mismatch.
Usage (from the audit folder): python ../../rows/X176/probes/p09_capability_fuzz.py OUT.jsonl [case ...]
"""
import json, os, sys, warnings

sys.path.insert(0, os.getcwd())
from harness import fuzzer  # noqa: E402

OPS = {
    "evalue": (lambda s: s.evalue(), lambda r: __import__("cleverly.sensitivity", fromlist=["x"]).evalue(r)),
    "marginal_bounds": (lambda s: s.marginal_bounds(gamma=(1.0, 1.5)),
                        lambda r: __import__("cleverly.sensitivity", fromlist=["x"]).marginal_sensitivity_bounds(r, gamma=(1.0, 1.5))),
    "missingness": (lambda s: s.missingness(gamma=(0.0, 1.0)),
                    lambda r: __import__("cleverly.sensitivity", fromlist=["x"]).missingness_tilt(r, gamma=(0.0, 1.0))),
    "tipping_gamma": (lambda s: s.tipping_gamma(),
                      lambda r: __import__("cleverly.sensitivity", fromlist=["x"]).tipping_gamma(r)),
}


def brief(kind, detail):
    if detail is None:
        return kind
    return {"outcome": kind, "type": detail.get("type"), "reason": detail.get("reason"),
            "message": (detail.get("message") or "")[:300], "where": detail.get("where")}


def surfaces(result, timeout):
    out = {}
    kind, caps, detail = fuzzer._outcome(lambda: {c.operation: (bool(c.available), str(c.status), c.cost, str(c.reason or "")[:200])
                                                  for c in result.sensitivity.capabilities}, timeout)
    out["caps"] = caps if kind == "ok" else brief(kind, detail)
    for op, (facade, free) in OPS.items():
        print("  op", op, type(result).__name__, list(getattr(result, "estimates", {}))[:4], flush=True)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fk, _, fd = fuzzer._outcome(lambda: free(result), timeout)
            ak, _, ad = fuzzer._outcome(lambda: facade(result.sensitivity), timeout)
        out[op] = {"free": brief(fk, fd), "facade": brief(ak, ad)}
    return out


fuzzer._surfaces = surfaces
fuzzer.OPTIONS = {"default": {}, "q_bounds": {"q_bounds": "observed"}}
out = sys.argv[1]
names = sys.argv[2:]
cases = [c for c in fuzzer.CASES if not names or c.name in names]
with open(out, "w") as handle:
    for case in cases:
        print("case", case.name, flush=True)
        fuzzer.run_case(case, n=600, timeout=300, handle=handle, current=os.environ.get("P09_CURRENT"))
