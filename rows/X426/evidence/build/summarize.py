"""Condense console logs and compare X385 failures. No source of study data."""
from pathlib import Path
import re
for name in ("static","quality","lint2","impact3","red","mar2","replays","design2","required3","near","oursfailed","basefailed","repaired","matrix","constant","constantbase","docsfinal"):
    file=Path(name+".log")
    if file.exists():
        lines=file.read_text().strip().splitlines()
        print(name,*lines[-(3 if name=='quality' else 2 if name=='lint2' else 1):])
def failures(name):
    return {s.split(" - ")[0]:s.partition(" - ")[2] for s in Path(name+".log").read_text().splitlines() if s.startswith("FAILED ")}
a,b=failures("constant"),failures("constantbase")
print("X385 failing IDs",len(a),len(b),"build only",sorted(a.keys()-b.keys()),"BASE only",sorted(b.keys()-a.keys()))
print("Different short summaries",sum(a[k]!=b[k] for k in a.keys() & b.keys()))
for k in sorted(a):
    if a[k]!=b.get(k):print(k)
print("Original failures",*failures("near"),sep="\n")
