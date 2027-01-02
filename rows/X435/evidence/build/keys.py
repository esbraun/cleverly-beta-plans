"""Run from library root. Inspect source and lean manifests without sampling."""
from pathlib import Path
import json
key = 2**96 + 435
print("fixture", key, hex(key))
files = list(Path("tests/studies").rglob("*.py"))
manifests = sorted(Path("tests/canonical").glob("*/manifest.json"))
roots = set()
def fields(d):
    if isinstance(d, dict):
        for k,v in d.items():
            if ("seed" in k or "root" in k) and type(v) is int: roots.add(v)
            fields(v)
    elif isinstance(d,list):
        for v in d: fields(v)
for f in manifests: fields(json.loads(f.read_text()))
assert key not in roots and {2026111001,2026111002} <= roots
print(len(manifests), "manifests", len(roots), "distinct integer seed or root fields", max(roots))
for f in files + manifests + list(Path("tests/canonical").glob("*/*seed*.*")):
    if f.suffix in {".gz",".parquet"}: continue
    s=f.read_text().replace("_","").lower()
    assert str(key) not in s and hex(key) not in s, f
    if "2**96" in s.replace(" ","") or "<<96" in s.replace(" ",""): print("review",f)
print(len(files),"study source files; no matching key")
counts=[]
for f in manifests:
    config=json.loads(f.read_text()).get("configuration",{})
    if isinstance(config,dict) and type(config.get("replicates")) is int:
        counts.append(config["replicates"])
print("max scalar configured replicates",max(counts))
assert max(counts)<2**32
for p in files:
    for i,line in enumerate(p.read_text().splitlines(),1):
        if "<<" in line and ("seed" in line.lower() or "32" in line):
            print(p,i,line.strip()[:140])
