"""Copy short logs from tmp to this evidence directory with LF and relative names."""
from pathlib import Path
import re
root=Path.cwd()
out=Path(__file__).parent
names="""red green full1 full2 mutations compare-base compare-tmle screen-base screen-tmle
static-tmle static-base route-tmle routes-tmle near-tmle near-base ruff-check ruff-format mypy
selection impact impact-checked prose-longitudinal-tmle prose-inference prose-replicate-weights docstring sphinx""".split()
for name in names:
    s=(root/"tmp"/(name+".log")).read_text(encoding="utf8")
    for prefix in (str(root),root.as_posix()):
        s=s.replace(prefix.replace("\\","\\\\")+"\\\\","").replace(prefix+"\\","").replace(prefix+"/","")
    s=re.sub(r"\x1b\[[0-9;]*m","",s)
    s=re.sub(r"[A-Za-z]:[\\/]Python\d+[\\/]Lib[\\/]","stdlib/",s)
    if name=="sphinx":
        lines=s.splitlines()
        s="\n".join(lines[:3]+[line for line in lines if "WARNING" in line or "ERROR" in line]+lines[-8:])+"\n"
    assert len(s.encode())<1000000,name
    (out/(name+".txt")).write_text(s,encoding="utf8",newline="\n")
    print(name,s.splitlines()[-1][:120])
assert (out/"base.jsonl").read_bytes()==(out/"build.jsonl").read_bytes()
assert (out/"smoke-base.json").read_bytes()==(out/"smoke-tmle.json").read_bytes()
for prefix in ("near","static"):
    def failed(tree):
        return sorted(line for line in (out/(prefix+"-"+tree+".txt")).read_text(encoding="utf8").splitlines() if line.startswith("FAILED "))
    assert failed("tmle")==failed("base")
for p in out.iterdir():
    assert p.stat().st_size<1000000 and b"\r" not in p.read_bytes(),p.name
print("Matching comparison, smoke and failure lists. LF, each under 1 MB.")

