import csv
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parents[2]/"X422/probes/count.py"))
for d in sorted(Path("tmle/tests/canonical").glob("adaptive_iptw*")):
    def rows(name):
        with (d/(name+".csv")).open() as f: return list(csv.DictReader(f))
    p=rows("properties")
    if p:
        for key in ("nonconverged_fits","max_rounds","failed_replicates"):
            print(d.name,key,max((float(x[key]) for x in p if x.get(key)),default=None))
    if (d/"agreement.csv").exists():
        g=[x for x in rows("agreement") if x["verdict"]=="True" and "one_step" not in x["scenario"]]
        print("gated",len(g),min((float(x["bound"])-max(float(x[k]) for k in
            ("gap_q99","se_gap_q99")),x["scenario"],x["estimand"]) for x in g))
        a=rows("failure-accounting")
        print("failure bounds",sorted(set((x["implementation"],x["failed"],x["allowed"]) for x in a)))
