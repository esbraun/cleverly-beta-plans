"""Run at the workspace root. Compare plan and mapping references to BASE."""
from pathlib import Path
import re
import subprocess
import ast
import sys
sys.stdout.reconfigure(newline="\n")

row = Path(__file__).resolve().parents[2]
source = Path("tmle/src/cleverly")
def git(*args):
    return subprocess.check_output(["git", "-C", "tmle", *args], encoding="utf8")

assert git("rev-parse", "HEAD").strip() == "ed1d27b3030825a8d7ecffc60b52ed516fdbde81"
plan = (row/"plan.md").read_text(encoding="utf8")
mapping = (row/"mapping.md").read_text(encoding="utf8")
refs = plan[plan.index("### 3.1"):plan.index("### 3.4")] + plan[plan.index("### 3.5"):plan.index("## 4. Tests")] + mapping
for text in refs.splitlines():
    file = ""
    for name, numbers in re.findall(r'\x60([\w/]+\.py)?(?::?([\d,-]+))?\x60', text):
        if name:
            file = name if name != "dose_response.py" and (source/name).exists() else "estimators/"+name
        if not numbers or not file:
            continue
        path = "src/cleverly/"+file
        hunks = git("diff","-U0","83bee4ba","HEAD","--",path)
        lines = git("show","HEAD:"+path).splitlines()
        def locate(line):
            shift = 0
            for a,b,c,d in re.findall(r"^@@ -(\d+),?(\d*) \+(\d+),?(\d*)", hunks, re.M):
                start, size = int(a), int(b or 1)
                if line < start or (not size and line == start):
                    break
                if line < start+size:
                    return int(c)
                shift += int(d or 1)-size
            return line+shift
        changed = [locate(int(x)) for x in numbers.split("-")]
        print(file, numbers, "->", "-".join(map(str,changed)), (lines[changed[0]-1:] or ["past end"])[0].strip()[:85])
for line, text in enumerate(mapping.splitlines(),1):
    if text.startswith("| ") and not text.startswith(("| ---","| reason today")):
        print("mapping",line,text)
for rev in ["83bee4ba","HEAD"]:
    tree = ast.parse(git("show",rev+":src/cleverly/_inference_status.py"))
    values = next(n.value.args[0] for n in tree.body if isinstance(n,ast.AnnAssign) and n.target.id=="STATUS_RECORDS")
    print(rev, len(values.keys), "shown", [k.value for k,v in zip(values.keys,values.values) if any(q.arg=="interval" and q.value.value=="shown" for q in v.keywords)])
