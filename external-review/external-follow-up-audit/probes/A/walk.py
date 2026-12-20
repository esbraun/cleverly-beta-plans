"""Run from outside both checkouts, with -B. First argument is the pinned source root."""
import ast
import ctypes
import gc
import importlib.metadata as md
import io
import json
import os
from pathlib import Path
import random
import re
import subprocess
import sys
import tempfile
import threading
import warnings
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
S = Path(sys.argv[1]).resolve()
if subprocess.check_output(["git", "-C", str(S), "rev-parse", "HEAD"], text=True).strip() != PIN:
    raise SystemExit("wrong checkout")
for key in ("OPENBLAS", "OMP", "MKL", "BLIS", "NUMEXPR"):
    os.environ[key + "_NUM_THREADS"] = "1"
os.environ.update(MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1", POLARS_MAX_THREADS="1")
sys.stdout.reconfigure(encoding="utf8", errors="replace", line_buffering=True)


def available():
    if sys.platform == "win32":
        buf = (ctypes.c_uint64 * 8)()
        buf[0] = 64
        assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(buf))
        return buf[2] / 2**30
    return int(re.search(r"MemAvailable:\s*(\d+)", Path("/proc/meminfo").read_text())[1]) / 2**20


def budget():
    free = available()
    if free < 2.65:
        raise SystemExit(f"pause for other tasks ({free:.2f} GiB available)")


def read(p):
    return (S / p).read_text(encoding="utf8")


def setup():
    # Use data and imports only. Do not load pytest, the project or a second cleverly.
    t = read("tests/unit/test_documentation_runtime.py")
    table = {}
    for statement in ast.parse(t).body:
        if isinstance(statement, (ast.Assign, ast.AnnAssign)):
            target = statement.targets[0] if isinstance(statement, ast.Assign) else statement.target
            if isinstance(target, ast.Name) and target.id in {
                "_FRAME", "_STUDY", "_EFFECT", "_RESULT", "_TRIAL", "_CONDITIONAL", "PRELUDES"
            }:
                exec(compile(ast.Module([statement], []), "fixtures", "exec"), table)
    return table["PRELUDES"]

def blocks(name):
    if name.endswith(".md"):
        text = read(name)
        for m in re.finditer(r"^\x60{3}python[ \t]*\n(.*?)^\x60{3}", text, re.S | re.M):
            yield 1 + text.count("\n", 0, m.start()), m[1], None
    else:
        for i, cell in enumerate(json.loads(read(name))["cells"], 1):
            if cell["cell_type"] != "code":
                continue
            stdout = "".join("".join(o["text"]) for o in cell["outputs"] if o.get("name") == "stdout")
            yield i, "".join(cell["source"]), stdout


def compare(a, b):
    return " ".join(a.split()) == " ".join(b.split())


def run(name, prelude, slow):
    import numpy as np
    import matplotlib.pyplot as plt
    np.random.seed(101)
    random.seed(101)
    state = {}
    print(name, "setup" if prelude else "standalone", "expect no unhandled errors")
    with patch("pandas.read_csv") if "_monkeypatch" in prelude else patch.dict({}):
        exec(prelude.replace('_monkeypatch.setattr(pd, "read_csv", lambda *args, **kwargs: _pooled)',
                             'pd.read_csv.return_value = _pooled'), state)
        for i, code, expected in blocks(name):
            budget()
            if not slow and re.search(r"\b(refute|bootstrap)\s*\(|n_bootstrap\s*=|n_replicates\s*=", code):
                print(i, "defer refits")
                continue
            if re.search(r"\bn_jobs\s*=\s*(?!1\b)\S", code):
                code = re.sub(r"\bn_jobs\s*=\s*-?\d+", "n_jobs=1", code)
                print(i, "force serial")
            timer = threading.Timer(900, lambda: os._exit(124))
            out, err = io.StringIO(), io.StringIO()
            timer.start()
            try:
                with redirect_stdout(out), redirect_stderr(err), warnings.catch_warnings():
                    exec(compile(code, f"{name}:{i}", "exec"), state)
                actual = out.getvalue()
                if expected is not None and not compare(actual, expected):
                    print(i, "stdout differs", repr(actual[:140]), "expected", repr(expected[:140]))
                else:
                    if name == "README.md":
                        print(actual)
                    print(i, "ok", repr(actual[:100]) if expected is None else "")
            except Exception as exc:
                print(i, type(exc).__name__, str(exc)[:350])
            finally:
                timer.cancel()
                plt.close("all")

def main():
    budget()
    import cleverly
    print(sys.version.split()[0], cleverly.__file__, md.version("cleverly"), available())
    fixtures = setup()
    docs = ["README.md"] + [p.relative_to(S).as_posix() for tree in
            ("getting-started", "user-guide", "technical-reference")
            for p in sorted((S / "docs" / tree).rglob("*.md"))]
    notebooks = [p.relative_to(S).as_posix() for p in sorted((S / "docs/examples").rglob("*.ipynb"))]
    for n in docs + notebooks:
        if not list(blocks(n)):
            continue
        if not any(k in n for k in sys.argv[2:] if not k.startswith("--")):
            continue
        try:
            run(n, fixtures[n] if n.endswith(".md") else "", "--refits" in sys.argv)
        except Exception as e:
            print(n, "setup failed", type(e).__name__, str(e)[:300])
        gc.collect()
    print("control: corrupt printed value", compare("estimate 1.2", "estimate 1.5"), "expected False")


if __name__ == "__main__":
    cwd = Path.cwd()
    with tempfile.TemporaryDirectory() as temp:
        os.environ["MPLCONFIGDIR"] = temp
        os.chdir(temp)
        try:
            main()
        finally:
            os.chdir(cwd)
