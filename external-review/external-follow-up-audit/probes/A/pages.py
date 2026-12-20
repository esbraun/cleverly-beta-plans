"""Run the reader-facing Python unchanged, one namespace per page, including refits.
Usage: python -B pages.py /workspace/cleverly-tmle [part/total] [name ...]
"""
import time
import ast, contextlib, io, json, os, platform, random, re, runpy, sys, tempfile, threading
from pathlib import Path
from importlib import metadata
from unittest.mock import patch

root = Path(sys.argv[1]).resolve()
part, total = map(int, (sys.argv[2] if len(sys.argv)>2 else "0/1").split("/"))
seed = 72113
extended = sys.argv[2:] == ["65/68", "twins-causal-inference"]
def record(**kw):
    print(json.dumps(kw), flush=True)

record(python=platform.python_version(), os=platform.platform(), threads={
    k:os.getenv(k+"_NUM_THREADS") for k in ("OMP","OPENBLAS","MKL")},
    versions={k:metadata.version(k) for k in ("cleverly","numpy","pandas","scipy","polars","matplotlib","scikit-learn","narwhals")})
import numpy as np
import cleverly
import matplotlib.pyplot as plt
record(package=Path(cleverly.__file__).parts[-3:])
fresh = runpy.run_path(str(root/"tests/notebook_freshness.py"))
assert fresh["text_moves"]("n = 2000", "n = 1999")
assert fresh["text_moves"]("ATE 1.513", "ATE 1.113")
runtime = (root/"tests/unit/test_documentation_runtime.py").read_text(encoding="utf8")
pre = {}
exec(runtime[runtime.index("_FRAME = "):runtime.index("TWINS_NOTEBOOK =")], pre)
docs = [root/"README.md"]
for folder in ("getting-started","user-guide","technical-reference","examples"):
    docs.extend(sorted((root/"docs"/folder).rglob("*.md")))
docs.extend([root/"docs/workflow.md", root/"docs/api/plotting.md"])
docs.extend(sorted((root/"docs/examples").rglob("*.ipynb")))
def show(*vals):
    for v in vals:
        if v is None: continue
        if hasattr(v,"_repr_html_"): v._repr_html_()
        if not fresh["is_figure_repr"](repr(v)): print(repr(v))

def timeout():
    print('CELL TIMEOUT',file=sys.__stderr__,flush=True)
    os._exit(124)

def run(page,cells,nb):
    random.seed(seed)
    np.random.seed(seed)
    errors, moves, outputs = [], {}, []
    with tempfile.TemporaryDirectory() as td, contextlib.chdir(td), patch.object(sys,'displayhook',show):
        ns = {"__name__":"__main__", "display":show}
        saved = np.get_printoptions()
        setup = pre["PRELUDES"].get(page,"")
        setup = setup.replace('_monkeypatch.setattr(pd, "read_csv", lambda *args, **kwargs: _pooled)', 'pd.read_csv = lambda *args, **kwargs: _pooled')
        import pandas as pd
        read_csv = pd.read_csv
        for key, code, expected in ([("setup-prelude",setup,"")] if setup else []) + cells:
            out = io.StringIO()
            if extended:
                started = time.monotonic()
                record(begin=key)
            guard = threading.Timer(5400 if extended else 900,timeout)
            guard.daemon = True
            guard.start()
            try:
                tree = ast.parse(code)
                last = tree.body.pop() if nb and tree.body and isinstance(tree.body[-1],ast.Expr) else None
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                    exec(compile(tree,page,"exec"),ns)
                    if last: show(eval(compile(ast.Expression(last.value),page,"eval"),ns))
                if nb:
                    diff = fresh["text_moves"](expected,out.getvalue())
                    if diff: moves[key] = str(diff)[:260]
                if page in ("README.md","docs/getting-started/quickstart.md"):
                    outputs.append(out.getvalue()[:6000])
            except Exception as e:
                errors.append([key,type(e).__name__,str(e)[:300]])
            finally:
                guard.cancel()
                if extended:
                    record(end=key, elapsed=round(time.monotonic()-started, 2),
                           errors=[e for e in errors if e[0]==key], move=moves.get(key))
        plt.close("all")
        np.set_printoptions(**saved)
        pd.read_csv = read_csv
    record(page=page,expected="all execute; compare notebook text",cells=len(cells),errors=errors,moves=moves,outputs=outputs)

jobs=[]
for path in docs:
    page = path.relative_to(root).as_posix()
    nb = page.endswith(".ipynb")
    s = path.read_text(encoding="utf8")
    if nb:
        cells = [(c["id"],"".join(c["source"]),fresh["stored_cell_text"](c["outputs"])) for c in json.loads(s)["cells"] if c["cell_type"]=="code"]
    else:
        cells = [(s.count("\n",0,m.start())+1,m[1],"") for m in re.finditer(r"^\x60{3}python\n(.*?)^\x60{3}",s,re.M|re.S)]
    if cells: jobs.append((page,cells,nb))
record(total_pages=len(jobs),total_cells=sum(len(c) for _,c,_ in jobs))
for page,cells,nb in jobs[part::total]:
    if len(sys.argv)>3 and Path(page).stem not in sys.argv[3:]: continue
    if extended:
        assert page == "docs/examples/twins-causal-inference.ipynb" and len(cells) == 22
    record(start=page)
    run(page,cells,nb)
