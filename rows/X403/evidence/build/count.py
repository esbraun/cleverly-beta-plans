"""Run at the reviewed parent. Count files under registered paths only."""
from tests.studies.evidence.registry import registered
from pathlib import Path
import json,csv,subprocess,re,ast
from collections import Counter
paths=Path("tests/studies")
pattern=re.compile(r'(?:repeats\[[^]]+\]|draws\[[^]]+\]|\b(?:repeat|draw))\.(?:estimates|inference)\b|\.node_fits\b')
affected=set(subprocess.check_output(["git","-C","../tmle","diff","--name-only","HEAD","--","tests/studies"],text=True).splitlines())
direct=set()
reads=set()
for f in paths.rglob("*.py"):
    s=f.read_text()
    if pattern.search(s):direct.add(str(f))
    if not re.search("repeats|node_fit",s):continue
    for n in ast.walk(ast.parse(s)):
        if isinstance(n,ast.Attribute) and n.attr in ("node_fit","node_fits","repeats"):
            if n.attr=="repeats" and ast.unparse(n.value) in {"plan","config","spec","arm","group"}:continue
            reads.add(str(f))
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ("getattr","hasattr") and len(n.args)>1 and getattr(n.args[1],"value","") in ("node_fit","node_fits","repeats"):reads.add(str(f))
print("modules",len(direct),len(reads),len(affected))
stats=Counter()
groups=list(registered())
dirs=[str(g.artifacts.resolve().relative_to(Path.cwd())) for g in groups]
index=subprocess.check_output(["git","ls-files","-t","--",*dirs],text=True).splitlines()
changed=re.compile(r'(?:repeats\[|node_fits?[.([]|(?:draw|split|node)[_ .-]+(?:support|label|reason|pvalue|ci|interval)\b)',re.I)
for directory in dirs:
    manifest=json.loads(Path(directory,"manifest.json").read_text())["study_module_sha256"]
    stats["manifests"]+=1
    count=0
    for item in index:
        if not item[2:].startswith(directory+"/"):continue
        if item.startswith("S "):stats["absent"]+=1;continue
        if not item.endswith(".csv"):continue
        with open(item[2:],encoding="utf-8-sig",newline="") as f:
            table=csv.reader(f)
            header=next(table,[])
            columns=[i for i,name in enumerate(header) if name in ("property","cell","scenario","estimand","implementation","metric","role","target","method","field","quantity")]
            match=any(map(changed.search,header))
            for row in table:
                count+=1
                ids=[row[i] for i in columns if i<len(row)]
                stats["single"]+=int("single_draw_reading" in ids)
                stats["hits"]+=int(match or any(map(changed.search,ids)))
    stats["rows"]+=count
    for label,files in zip(("regex","ast","affected"),(direct,reads,affected)):
        if files.intersection(manifest):
            stats[label]+=1
            stats[label+"_rows"]+=count
print(stats)
