"""From workspace root run this file with an empty scratch directory argument.

Writes variants of review 7 probes only. Follow the plan for calls and harness paths.
"""

import sys
from pathlib import Path

src = Path(__file__).parent
out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
assert not any(out.iterdir())

# Retry identical blocks without changing the original trajectory.
s = (src / "root_search_probe.py").read_text(encoding="utf8")
retry = s[s.index("def search"):s.index("def job")]
retry = retry.replace("def search", "def retry").replace("range(51)", "range(201)")
retry = retry.replace("update == 50", "update == 200")
retry = retry.replace("np.sqrt(EPS) * w.sum()", ".01 * np.linalg.norm(score)")
retry = retry.replace("return block.design.coefficient(whiten @ beta)", "return update")
retry = retry.replace("    FAILED.append(attainable(block, box))", "")
s = s.replace("def search", retry + "def search")
s = s.replace("    FAILED.append(attainable(block, box))", """    v = attainable(block, box)
    FAILED.append(v)
    if v is not None and v <= 1: RETRIES.append(retry(block, box))""")
s = s.replace("FAILED = []", "FAILED = []\nRETRIES = []")
s = s.replace("    FAILED.clear()", "    FAILED.clear(); RETRIES.clear()")
s = s.replace('"key": key,', '"key": key, "retry":list(RETRIES),')
(out / "search.py").write_text(s, encoding="utf8")

s = (src / "explicit_probe.py").read_text(encoding="utf8")
s = s.replace("import fit_probe", """sys.path.append(str(Path("plans/rows/X314").resolve()))
import fit_probe
fit_probe.PAIRS.update(b005=(.005,.995), b002=(.002,.998))""")
s = s.replace("row.update(explicit=", "row.update(last=hits[-1] if hits else None, explicit=")
(out / "contact.py").write_text(s, encoding="utf8")
s = s.replace("    solve = dispatch.solve_treatment", """    import search
    from cleverly.fluctuation import _treatment_fit
    _treatment_fit._box_root = search.search
    search.FAILED.clear()
    search.RETRIES.clear()
    solve = dispatch.solve_treatment""")
s = s.replace("row.update(last=", "row.update(retry=list(search.RETRIES), attainable=list(search.FAILED),last=")
(out / "sparse.py").write_text(s, encoding="utf8")
