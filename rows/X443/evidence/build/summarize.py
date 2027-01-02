import re
from pathlib import Path
from collections import Counter

out=Path(__file__).parent
for name in ["static","base-static","routes","types","format","lint","docs2","base-docs"]:
    path=Path("..")/(name+".log")
    if not path.exists():
        continue
    data=re.sub(r"\x1b\[[0-9;]*m","",path.read_text())
    for tree in ["tmle","base"]:
        data=data.replace(str(Path.cwd().parent/tree)+"/","")
    data=re.sub(r"^/[^:\n]*/([^/:\n]+\.py):",r"\1:",data,flags=re.M)
    if "docs" in name:
        warnings=sorted(x.split(":docstring of ")[-1] for x in data.splitlines() if "WARNING:" in x)
        (out/(name+"-refs.txt")).write_text("\n".join(warnings)+"\n")
        print(name,Counter(x.split("WARNING: ")[-1] for x in warnings))
    else:
        (out/(name+".txt")).write_text(data)
    print(name,data.splitlines()[-1:] )
