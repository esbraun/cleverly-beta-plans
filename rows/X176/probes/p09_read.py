"""Summarize p09 records: capability mismatches, crashes, free-vs-facade differences."""
import collections, json, sys

rows = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
fits = [r for r in rows if r.get("fit") == "fit" and isinstance(r.get("surfaces"), dict)]
print(len(rows), "records", len(fits), "fits")
mism, crash, diff, ex = collections.Counter(), collections.Counter(), collections.Counter(), {}
for r in fits:
    s = r["surfaces"]; caps = s.get("caps")
    if not isinstance(caps, dict):
        print("caps fail", r["case"], r["estimand"], r["method"], caps); continue
    for op in ("evalue", "marginal_bounds", "missingness", "tipping_gamma"):
        free, fac = s[op]["free"], s[op]["facade"]
        fk = free if isinstance(free, str) else free["outcome"]
        ak = fac if isinstance(fac, str) else fac["outcome"]
        key = (r["case"], r["estimand"], r["method"], r["options"], op)
        for k, d in ((fk, free), (ak, fac)):
            if k in ("crash", "timeout"):
                crash[(op, k, d.get("type"), d.get("where"))] += 1; ex[("crash", op, d.get("where"))] = (key, d)
        cap = caps.get(op)
        if cap is None: continue
        if cap[0] and fk != "ok": mism[("available-but-" + fk, op)] += 1; ex[("a", op, fk)] = (key, cap, free)
        if not cap[0] and fk == "ok": mism[("unavailable-but-ok", op)] += 1; ex[("u", op)] = (key, cap)
        if fk != ak and not (fk == "ok" and ak == "refused" and not cap[0]): diff[(op, fk, ak)] += 1; ex[("f", op, fk, ak)] = (key, free, fac)
print("mismatch", dict(mism)); print("crash", dict(crash)); print("free vs facade", dict(diff))
for k, v in ex.items(): print(k, json.dumps(v)[:600])
