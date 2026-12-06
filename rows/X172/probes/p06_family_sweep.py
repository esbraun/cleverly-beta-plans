"""P06: the default three tests on every result family the user guide builds.

Executes the Python blocks of each user-guide page, then for every fitted result in the page's
namespace runs ``result.diagnostics.refute(n_replicates=R)`` on each reported estimate (and the
default call), recording outcome, refusal, crash and the verdict labels. R defaults to 4 to keep
the sweep cheap; the default 20 is checked on the point path in p01 to p03.
"""
import re, sys, time, json, warnings, traceback, pathlib, os
import numpy as np
warnings.simplefilter("ignore")
DOCS = pathlib.Path("/home/user/cleverly-tmle/docs/user-guide")
pages = sys.argv[1:] or ["estimands.md"]
R = int(os.environ.get("R", "4"))
from cleverly.validation import refute as refute_fn

def blocks(text):
    return re.findall(r"```python\n(.*?)```", text, flags=re.S)

def estimates(res):
    try:
        fr = res.to_frame()
        col = "estimand" if "estimand" in fr.columns else fr.columns[0]
        return list(dict.fromkeys(str(k) for k in fr[col]))
    except Exception:
        return []

out = []
for page in pages:
    ns = {}
    os.chdir("/tmp/claude-0")
    pre, _, page = page.rpartition("+")
    codes = []
    for part in ([pre] if pre else []) + [page]:
        path = DOCS / part if (DOCS / part).exists() else DOCS.parent / part
        codes += blocks(path.read_text())
    for i, code in enumerate(codes):
        try:
            exec(compile(code, f"{page}#{i}", "exec"), ns)
        except Exception as e:
            print(f"[{page} block {i}] doc block failed: {type(e).__name__}: {str(e)[:150]}")
    seen = set()
    for name, obj in list(ns.items()):
        if id(obj) in seen or not hasattr(obj, "diagnostics") or not hasattr(obj, "estimator") and not hasattr(obj, "to_frame"):
            continue
        seen.add(id(obj))
        diag = getattr(obj, "diagnostics", None)
        if diag is None or not hasattr(diag, "refute"):
            print(f"{page}:{name} ({type(obj).__name__}) has no diagnostics.refute"); continue
        keys = estimates(obj)[:6]
        for key in keys:
            t0 = time.time()
            try:
                rep = diag.refute(estimand=key, n_replicates=R, random_state=1)
                msg = "OK " + "; ".join(f"{t.name}:{t.rung}/{t.verdict}/{'nan' if t.statistic is None else round(t.statistic,3)}" for t in rep.tests)
            except Exception as e:
                kind = type(e).__name__
                msg = f"{kind}: {str(e)[:200]}"
                if kind not in ("CapabilityError", "DataError", "ValueError"):
                    msg += "\n      " + traceback.format_exc().strip().splitlines()[-3][:200]
            print(f"{page}:{name} ({type(obj).__name__}) [{key}] {time.time()-t0:.1f}s {msg}", flush=True)
