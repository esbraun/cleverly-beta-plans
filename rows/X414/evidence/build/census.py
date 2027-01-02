"""Run from the library root. Print each candidate once with its first line per concern."""
from pathlib import Path
from collections import Counter
import re
import subprocess

rules = {
    "registry": r"\b_support(?:_rows|_families|_folds)?\b|\bsupport_dispositions\b",
    "floor": r"\b(?:_?MEASURED_POINT_FLOORS|POINT_ESTIMAND_FLOORS|_UNMEASURED_POINT_ENTRIES|MODEL_ENTRY_RAISES|estimand_interval_floor|package_floor|over_package|estimand_floors?|floor_family|point_fit_floor_family|cluster_interval_floor|CLUSTER_INTERVAL_FLOORS)\b",
    "field": r"\b(?:Support(?:Key|Row|Label)?|(?:\w+_)?support_(?:label|limits|reason|evidence|conditions|column|notes)|(?:band|pooled|simultaneous|fold_evaluated|bootstrap)_support)\b|\.support\b(?!\()|['\"]support['\"]|\bsupport\s*=",
    "text": r"(?i)\b(?:support (?:rows?|registry|label|key|classification|record|floor|disposition)s?|experimental|rerun pending|point[- ]floors?)\b"
}
counts = Counter()
for file in subprocess.check_output(["git","ls-files","--", ".",":(exclude)tests/canonical"],text=True).splitlines():
    p = Path(file)
    if not p.is_file() or p.suffix not in {".md",".py",".rst",".yml",".yaml",".toml",".ipynb",".sh"}:
        continue
    s = p.read_text()
    hits = {k:s.count("\n",0,m.start())+1 for k,v in rules.items() if (m:=re.search(v,s))}
    if hits:
        area = "/".join(p.parts[:2]) if file.startswith("tests/") else p.parts[0]
        counts[area,"all"] += 1
        for k in hits:
            counts[area,k] += 1
        print(file,*[f"{k}:{n}" for k,n in hits.items()])
for area in sorted({k for k,_ in counts}):
    print("#",area,*[counts[area,k] for k in (*rules,"all")])

import ast
direct = Counter()
for folder in ("src","tests"):
    for p in sorted(Path(folder).glob("**/*.py") if folder=="src" else (p for d in Path(folder).iterdir() if d.name!="canonical" for p in ([d] if d.is_file() and d.suffix==".py" else d.rglob("*.py")))):
        text=p.read_text()
        if not re.search(r"_support|support_dispositions|POINT_ESTIMAND_FLOORS|MODEL_ENTRY_RAISES",text):
            continue
        tree=ast.parse(text)
        def uses(n):
            if isinstance(n,(ast.ImportFrom,ast.Import)):
                return any(re.search(r"(^|\.)(_support(_rows|_families|_folds)?|support_dispositions)(\.|$)",
                                     (getattr(n,"module","") or "")+"."+a.name) for a in n.names)
            return isinstance(n,(ast.Attribute,ast.Name)) and getattr(n,"attr",getattr(n,"id","")) in {
                "POINT_ESTIMAND_FLOORS","_MEASURED_POINT_FLOORS","_UNMEASURED_POINT_ENTRIES","MODEL_ENTRY_RAISES"}
        sites=sorted({n.lineno for n in ast.walk(tree) if uses(n)})
        if sites:
            area=p.parts[1] if folder=="tests" else "src"
            direct[area]+=1
            print("direct",str(p),*sites)
print("imports",direct)

status = re.compile(
    r"few_cluster(?:_estimand)?_plugin|unmeasured_estimand_plugin|sparse_arm_plugin|"
    r"FEW_CLUSTER\w*STATUS|UNMEASURED_ESTIMAND_STATUS|SPARSE_ARM_STATUS|"
    r"\b\w*STATUSES\b|influence_curve[\"']|\b(?:is_labelled|supplies_inference|"
    r"status_record|precedent_status|spread_name|refuse_inference|inference_status|"
    r"below_floor|cluster_floor)\b|\.inference\b|\bstatus\s*(?:!=|==|in |not in )"
)
for p in sorted(Path("src/cleverly").rglob("*.py")):
    for i,line in enumerate(p.read_text().splitlines(),1):
        if status.search(line):
            print("status",p,i,line.strip())
