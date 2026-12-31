from pathlib import Path
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/"src")
from tests.studies.evidence import interval_audit,asymmetric_audit
from tests.studies.x334_gates import CORRELATED,HAZARD
out=[]
for audit in interval_audit,asymmetric_audit:
    out.append(audit.write_screen({CORRELATED,HAZARD}).name)
    print(out[-1],flush=True)
Path(__file__).with_suffix(".txt").write_text("\n".join(out)+"\n",newline="\n")
