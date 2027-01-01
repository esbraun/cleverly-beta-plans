from pathlib import Path
import csv
import re
import subprocess
from tests.studies.evidence.registry import registered

root=Path("tmle").resolve()
records=registered()
paths=set(subprocess.check_output(["git","-C",str(root),"ls-files","tests"],text=True).splitlines())
absent={p for p in paths if not (root/p).exists()}
sources={p for p in paths if p.endswith(".py") and p.startswith(("tests/studies/","tests/canonical/"))}
print("registered",len(records),"source files",len(sources))
hits=[]
for p in sorted(sources):
    for i,line in enumerate((root/p).read_text().splitlines(),1):
        if re.search(r"""['"](best|iterate)['"]|\biterate\s*=""",line):
            hits.append((p,i,line.strip()[:90]))
print("inspect",len(hits),hits[:12])
n=rows=flag=missing=0
for r in records:
    folder=r.artifacts.resolve()
    rel=folder.relative_to(root).as_posix()+"/"
    missing+=sum(p.startswith(rel) for p in absent)
    seen=False
    for name in ['summary.csv','properties.csv','performance-tests.csv','equivalence.csv']:
        file=folder/name
        if not file.exists():
            continue
        seen=True
        with file.open(newline='') as stream:
            for j,row in enumerate(csv.reader(stream),1):
                if j==1:
                    continue
                rows+=1
                if any(re.search(r'\bbest\b',v) for v in row):
                    flag+=1
                    if flag<=3:
                        print(r.slug,name,j)
    n+=seen
print("tables at",n,"studies",rows,"rows",flag,"best mentions",missing,"absent files counted per record")
