"""Run from the parent of tmle and plans, with BASE on PYTHONPATH."""
import ast
import csv
import subprocess
from collections import Counter
from pathlib import Path
import cleverly
from cleverly import _inference_status as s, _longitudinal_floors as live
from tests.studies import clustered_panel_laws as law

root = Path(cleverly.__file__).resolve().parents[2]
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()).as_posix())
def git(*args):
    return subprocess.check_output(["git", "-C", root, *args], text=True)
print(git("rev-parse","HEAD").strip())
assert git("rev-parse","HEAD").strip() == "edd7cb45c590c772503660c31868caca9dd77a6e"
here = Path(__file__).resolve().parents[2]
def rows(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))
old = {n.target.id: ast.literal_eval(n.value) for n in ast.parse(git("show","3447345d:src/cleverly/_longitudinal_floors.py")).body if isinstance(n,ast.AnnAssign)}
names = {d.package:d.name for d in law.DESIGNS}
def key(f,d,k):
    return f,names[d if isinstance(d,s.PanelDesign) else s.PanelDesign(*d)],k
means = {key(f,d,k):v for f,d,vs in old["FLOORS"] for k,v in zip(old["POLICY_KINDS" if d[1]=="continuous" else "CATEGORICAL_KINDS"],vs,strict=True) if v is not None}
means.update({key(f,d,k):v for f,d,k,v in old["ENTRY_RAISES"]})
def models(table):
    m = {}
    for family in ("MODEL_FLOORS","MODEL_ENTRY_RAISES"):
        for f,d,vs in old[family]:
            for k,v in zip(old["MODEL_KINDS"],vs,strict=True):
                q=key(f,d,k)
                if v is not None:
                    m[q]=max(m.get(q,0),v)
                if k=="msm_identity":
                    m[q]=max(m[q],*(b for (g,t,_),b in table.items() if (g,t)==q[:2]))
                if d==(1,2,"none","end"):
                    m[q]=max(m[q],table[f,names[s.PanelDesign(*d)],"arm_mean_always_never"])
    return m
eligible={q for q,v in means.items() if v<40}
ledger=rows(here/"probes/rev4/entries.csv")
frozen={(r["family"],r["design"],r["kind"]):int(r["shipped"]) for r in ledger}
assert len(frozen)==len(ledger)==281
assert frozen=={q:v for q,v in (means|models(means)).items() if v<40 and q[2].startswith(("rule_","stochastic_","msm_")) and not law.DESIGNS_BY_NAME[q[1]].continuous}
shared=frozen.keys() & eligible
measured={key(f,d,k) for (f,d),ks in live.MEASURED_KINDS.items() for k in ks}
screen={key(*q) for q in live.UNMEASURED_ENTRIES}
print("eligible",len(eligible),"measured",len(measured),"unverified",len(screen))
print("missing",eligible-(screen|measured),"extra",(screen|measured)-eligible)
print("shared",len(shared),Counter(q[2] for q in shared))
print("remaining",len(eligible-shared),Counter(q[2] for q in eligible-shared))
assert len(eligible)==364 and eligible==screen|measured and not screen&measured
assert len(shared)==187 and shared=={q for q in eligible if q[2].startswith(("rule_","stochastic_"))}
record=here.parent/"X353/probes/floors"
cells=rows(record/"six-cells.csv")
assert len({r["cell"] for r in cells})==len(cells)==912 and all(r["decision"]=="pass" for r in cells)
six=[line.split() for line in (record/"six-floors.out").read_text().splitlines()]
assert {tuple(r[:3]):int(r[-1]) for r in six}=={q:means[q] for q in measured}
assert sum(int(r[6]) for r in six)==len(cells)
print("six measured entries",len(cells),"distinct passing cells")
actual={key(*q):v for q,v in s.LONGITUDINAL_ESTIMAND_FLOORS.items()}
final=means|dict.fromkeys(screen,40)
expected=final|models(final)
diff=[(q,expected.get(q),actual.get(q)) for q in sorted(expected.keys()|actual.keys()) if expected.get(q)!=actual.get(q)]
print("final floors",len(actual),"including",len(models(final)),"model links. Differences",diff)
assert not diff
print("PASS")
