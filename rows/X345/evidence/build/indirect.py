"""Search imported test fixtures as well as calls in each test."""
from pathlib import Path
import re
from tests.tiers import tier_of
d=Path(__file__).resolve().parent
seen=set((d/"tests.txt").read_text().splitlines())
methods=re.compile(r"\b(?:\w*TMLE(?:Method)?|\w*LTMLE|SDR|IPSI|AdaptiveIPTW|MediationTMLE|SequentialIPW|SequentialGComputation|ParametricGFormula|CausalStudy|tmle|ltmle|fit_tmle|fit_ltmle|estimate|fit_trial_effect|assess_score|targeting_curve)\s*\(")
fs={f.stem:f.read_text(encoding="utf8") for f in Path("tests").rglob("*.py") if f.stem not in ("__init__","conftest")}
active={k for k,s in fs.items() if methods.search(s)}
def imports(s):
    # Only modules actually imported from tests, including sibling fixtures.
    ret=set()
    for line in s.splitlines():
        line=line.strip()
        if not line.startswith(("from tests", "from .", "import tests")):continue
        module=line.split()[1].split(".")[-1]
        if module in fs:
            ret.add(module)
        elif " import " in line:
            ret.add(line.split(" import ")[1].split(" ")[0])
    return ret
edges={k:imports(v)&fs.keys() for k,v in fs.items()}
for _ in range(2):
    active|={k for k,v in edges.items() if v&active}
files=[]
for f in sorted(Path("tests").rglob("test_*.py")):
    if f.name in {"test_method_evidence.py","test_constant_arm_any_outcome.py"} or f.as_posix() in seen or tier_of(f)=="static":continue
    if f.stem in active and re.search(r"\b\w*(?:fit|estimate|result|tmle|trial|panel|effect|predict|curve|recipe|walk)\w*\(",fs[f.stem],re.I):
        files.append(f.as_posix())
print(len(files))
(d/"indirect.txt").write_text("".join(f+"\n" for f in files),newline="\n")
