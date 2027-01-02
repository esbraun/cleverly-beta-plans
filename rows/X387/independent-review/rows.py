"""Which registered studies hold a row whose estimate the new rule can restore:
exact class LTMLE/TMLE, a regime or regimen mean at an endpoint, one or two visits."""
import csv,sys
from pathlib import Path
sys.path.insert(0,"/home/user/x387")
from tests.studies.evidence.registry import registered
import subprocess
n=0
for s in registered():
    p=s.artifacts/"summary.csv"
    rows=[]
    for q in ("summary.csv","property-summary.csv","property_summary.csv"):
        t=s.artifacts/q
        if t.exists(): rows+=list(csv.DictReader(t.open()))
    text=" ".join(sorted({str(v) for r in rows for k,v in r.items() if k in("estimand","cell","parameter","target")}))
    if "ey_regime" in text: 
        n+=1; print(s.slug,sorted({r.get("estimand","") for r in rows if r.get("estimand","").startswith("ey_regime")})[:4])
print(n)
