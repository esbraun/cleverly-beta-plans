import sys, json, importlib.util
spec = importlib.util.spec_from_file_location("att_read", sys.argv[1]); ar = importlib.util.module_from_spec(spec); spec.loader.exec_module(ar)
s = ar.s
held = s.inputs()
f0 = ar.forecast(held)
print("held", json.dumps(f0["predictive"]), f0["plugin"], f0["family"] if not hasattr(f0["family"],"__dict__") else f0["family"])
# fake fresh = 4x held for E1 and rule3 (as if fresh reads equal held proportions)
fake = {"att_pool": {c: {k: 4*v for k, v in held["att_pool"][c].items()} for c in s.ATT_POOL},
        "att_rule1": {c: {"N": 4*held["att_rule1"][c]["N"], "bands": {b: {k: 4*v for k, v in d.items()} for b, d in held["att_rule1"][c]["bands"].items()}} for c in s.ATT_POOL},
        "shares": {c: {e: {k: 4*v for k, v in held["rule3"]["shares"][c][e].items()} for e in s.ATT4} for c in s.RULE3_CELLS}}
hf = ar.combined(held, fake)
f1 = ar.forecast(hf)
print("4x", json.dumps(f1["predictive"]), f1["plugin"], f1["family"])
f2 = ar.forecast(held)
print("held again equal:", f2["predictive"] == f0["predictive"], f2["family"] == f0["family"])
print("rule3 law held", ar.rule3_law(held))
rows = ar.rule1_verdict(held); print("held rule1 rejects", [r for r in rows if r.get("rejected")])
print("att_pool keys", list(held["att_pool"].keys()), "rule1 keys", list(held["att_rule1"].keys()))
print("errors flag", s.ERROR_FLAG, "pool members", s.ATT_POOL)
print("pair", {c: s.BY_NAME[c].pair for c in ar.CELLS})
