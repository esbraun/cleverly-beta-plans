"""Run after search.py and the scoped checks."""
from pathlib import Path
import re
from tests.tiers import STATIC
folder=Path(__file__).parent
commands=(folder/'checks.sh').read_text()
selected=set()
for names in re.findall(r'tests/unit/test_\{([^}]+)\}',commands):
 selected.update("tests/unit/test_"+name+".py" for name in names.split(","))
for file in Path("tmle/tests/unit").glob("test_*.py"):
 if file.stem[5:] in STATIC or file.stem.endswith("_sites"):
  selected.add(str(file.relative_to("tmle")))
hits={line.split()[0] for line in Path("hits.txt").read_text().splitlines()}
for name,items in (("selected",selected),("deferred",hits-selected)):
 (folder/(name+".txt")).write_text("".join(f+"\n" for f in sorted(items)))
 print(name,len(items))
print("candidates",len(hits))
