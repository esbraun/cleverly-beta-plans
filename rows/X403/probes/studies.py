"""Run from workspace root. Inventory recorded cells and changes to their source, no fits."""
import csv
import json
from pathlib import Path
import re
import subprocess
from time import process_time

start = process_time()
from tests.studies.evidence.registry import registered
root = Path("tmle").resolve()
files = subprocess.check_output(["git","-C","tmle","ls-files","-t","tests/canonical"],text=True)
tables = {}
for entry in files.splitlines():
    path = root/entry[2:]
    if path.suffix == ".csv" or entry.startswith("S "):
        tables.setdefault(path.parent,[]).append((path,entry[0]))

# Direct readers of complete estimates, draw SEs, node fits or replaced records.
# The migration changes their source from a result attribute to the original private tuple.
pattern = re.compile(r'(?:repeats\[[^]]+\]|draws\[[^]]+\]|\b(?:repeat|draw))\.(?:estimates|inference)\b|\.node_fits\b')
sources = {}
for p in (root/"tests/studies").rglob("*.py"):
    if pattern.search(p.read_text(encoding="utf8")):
        sources[p.relative_to(root).as_posix()] = p.stem
print("reader candidates",sorted(sources.values()))
out = []
matches = set()
changed = re.compile(r'(?:repeats\[|node_fits?[.([]|(?:draw|split|node)[_ .-]+(?:support|label|reason|pvalue|ci|interval)\b)',re.I)
for study in registered():
    directory = study.artifacts.resolve()
    manifest = directory/"manifest.json"
    modules = json.loads(manifest.read_text(encoding="utf8"))["study_module_sha256"] if manifest.exists() else {}
    candidates = sorted(sources[p] for p in modules if p in sources)
    rows = hits = single = skipped = 0
    for parent,entries in tables.items():
        if parent!=directory and directory not in parent.parents:
            continue
        for p,status in entries:
            if status=="S":
                skipped+=1
                continue
            with p.open(encoding="utf-8-sig",newline="") as stream:
                reader=csv.reader(stream)
                header=next(reader,[])
                columns=[i for i,name in enumerate(header) if name in ("property","cell","scenario","estimand","implementation","metric","role","target","method","field","quantity")]
                fields=[name for name in header if changed.search(name)]
                for row in reader:
                    rows+=1
                    ids=[row[i] for i in columns if i<len(row)]
                    single+=int("single_draw_reading" in ids)
                    found=fields+[s for s in ids if changed.search(s)]
                    if found:
                        hits+=1
                        matches.add((study.slug,str(found)[:110]))
    out.append((study.slug,rows,single,hits,skipped," ".join(candidates),int(manifest.exists())))
with Path(__file__).with_name("screen.csv").open("w",encoding="utf8",newline="") as stream:
    writer=csv.writer(stream,lineterminator="\n")
    writer.writerow(("study","available_rows","single_draw_reading","check_fields","sparse_files","possible_readers","manifest"))
    writer.writerows(out)
print("studies, rows, single, hits, missing files, possible readers, no manifest",len(out),*(sum(r[i] for r in out) for i in range(1,5)),sum(bool(r[5]) for r in out),sum(not r[6] for r in out))
print("no rows",[r[0] for r in out if not r[1]])
print("review",sorted(matches)[:15])
print("cpu",process_time()-start)
