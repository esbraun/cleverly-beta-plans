import sys, json, importlib.util
from pathlib import Path
spec = importlib.util.spec_from_file_location("att_read", sys.argv[1]); ar = importlib.util.module_from_spec(spec); spec.loader.exec_module(ar)
s=ar.s; held=s.inputs()
dp = ar.dev_part(Path(sys.argv[2]))
dhf = ar.combined(held, dp)
print("dev+held law", ar.rule3_law(dhf))
print("dev+held rejects", [r for r in ar.rule1_verdict(dhf) if r.get("rejected")])
f=ar.forecast(dhf); print("dev+held", f["predictive"]["att_rule1"], f["predictive"]["rule3a att"], f["plugin"], f["family"])
