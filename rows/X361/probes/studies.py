"""python studies.py. Count exposure to changing every known guarded complete arm fit.
Names from the study runners, rows from the registry's local primary/property summaries.
Counts are rows, not independent draws or changed bytes.
"""
from tests.studies.evidence.registry import registered
from pathlib import Path
import csv, re
from collections import Counter

def classify(directory,kind,row):
    if kind=="primary":
        if not row.get("implementation","").startswith("cleverly"): return
        if directory=="known_mechanism_drtmle" and row["scenario"] in {"guard_q","guard_qg","guard_g"}:
            return "arm"
        if directory=="drtmle_one_wrong" and row["scenario"]=="q_wrong_g_known": return "arm"
        return
    name=row.get("cell","")
    if directory=="projection_methods" and name.startswith("dr_known"): return "projection"
    if directory=="known_mechanism_drtmle" and name in {"ate__drtmle_known__"+x for x in ("Q","g","Qg")}: return "arm"
    if directory=="drtmle_one_wrong" and name.startswith("q_wrong_g_known__"): return "arm"
    if directory=="refuter_calibration_point" and name.startswith("D1__"): return "arm"
    if directory=="clustered_arm_reference" and name.startswith("drtmle14__"): return "arm"
    if directory.startswith("few_cluster_") and name.startswith("drtmle_known"):
        if "-projection_" in name: return "projection"
        if "-ey_obs" in name: return "natural"
        return "arm"
    if re.search("drtmle_known|drtmle14|q_wrong_g_known",name) and not name.endswith("__none"):
        return "inspect"

def run():
    seen=set()
    missing=[]
    records=registered()
    for item in records:
        d=Path(item.artifacts)
        counts=Counter()
        for kind,name in [("primary","summary.csv"),("property","properties.csv")]:
            p=d/name
            if not p.exists():
                missing.append((item.slug,name))
                continue
            with p.open(encoding="utf-8-sig",newline="") as h:
                for row in csv.DictReader(h):
                    tag=classify(d.name,kind,row)
                    if tag:
                        counts[kind,tag]+=1
                        if tag=="arm": seen.add(item.slug)
        if counts: print(item.slug,dict(counts))
    print("arm studies",len(seen),"registered",len(records))
    print("missing small tables",Counter(n for _,n in missing))
    print("missing in matched studies",[m for m in missing if m[0] in seen])
if __name__=="__main__": run()
