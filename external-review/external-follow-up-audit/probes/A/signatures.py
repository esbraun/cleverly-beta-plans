"""python -B signatures.py PATH_TO_PINNED_CHECKOUT. Never execute example code."""
import ast
import importlib
import inspect
import json
import os
import platform
import random
import re
import sys
from collections import Counter
from pathlib import Path

threads = ("MKL", "OPENBLAS", "OMP", "NUMEXPR", "POLARS_MAX")
for name in threads:
    os.environ[name + ("_THREADS" if name == "POLARS_MAX" else "_NUM_THREADS")] = "1"
os.environ["MPLBACKEND"] = "Agg"
seed = 72113
random.seed(seed)
import numpy as np
np.random.seed(seed)
import cleverly

root = Path(sys.argv[1]).resolve()


def examples():
    docs = root / "docs"
    for path in [root / "README.md", *sorted(docs.rglob("*.md")), *sorted(docs.rglob("*.ipynb"))]:
        page = path.relative_to(root)
        if set(page.parts) & {"generated", "_build", ".ipynb_checkpoints"}:
            continue
        text = path.read_text(encoding="utf8")
        if path.suffix == ".ipynb":
            cells = [(c["id"], "".join(c["source"])) for c in json.loads(text)["cells"]
                     if c["cell_type"] == "code"]
        else:
            cells = [(text.count("\n", 0, m.start()) + 1, m[1])
                     for m in re.finditer(r"^\x60{3}python\n(.*?)^\x60{3}", text, re.M | re.S)]
        if cells:
            yield page.as_posix(), cells


def import_names(node):
    for a in node.names:
        module = node.module if isinstance(node, ast.ImportFrom) else a.name
        if not module or module.split(".")[0] != "cleverly":
            continue
        if isinstance(node, ast.ImportFrom):
            yield a.asname or a.name, module, a.name
        else:
            yield a.asname or module.split(".")[0], module, None


def load(module, name, alias):
    obj = importlib.import_module(module)
    if name is None:
        return cleverly if alias == "cleverly" else obj
    if hasattr(obj, name):
        return getattr(obj, name)
    return importlib.import_module(module + "." + name)


def direct(expr, names):
    attrs = []
    while isinstance(expr, ast.Attribute):
        attrs.append(expr.attr)
        expr = expr.value
    if isinstance(expr, ast.Name) and expr.id in names:
        return expr.id, attrs[::-1]


def keys(expr, assignments):
    if isinstance(expr, ast.Name):
        expr = assignments.get(expr.id)
    if isinstance(expr, ast.Dict):
        result = set()
        for k, v in zip(expr.keys, expr.values):
            if k is None:
                result.update(keys(v, assignments))
            elif isinstance(k, ast.Constant) and isinstance(k.value, str):
                result.add(k.value)
            else:
                raise LookupError
        return result
    if (isinstance(expr, ast.Call) and ast.unparse(expr.func) == "dict" and not expr.args
            and all(k.arg for k in expr.keywords)):
        return {k.arg for k in expr.keywords}
    raise LookupError


def bind(call, signature, assignments):
    count = 0
    for a in call.args:
        if not isinstance(a, ast.Starred):
            count += 1
            continue
        seq = a.value
        if isinstance(seq, ast.Name):
            seq = assignments.get(seq.id)
        if isinstance(seq, (ast.Tuple, ast.List)) and not any(isinstance(i, ast.Starred) for i in seq.elts):
            count += len(seq.elts)
        elif isinstance(seq, ast.Call) and isinstance(seq.func, ast.Attribute) and seq.func.attr == "values":
            count += len(keys(seq.func.value, assignments))
        else:
            raise LookupError
    keywords = {}
    for kw in call.keywords:
        for key in ([kw.arg] if kw.arg else sorted(keys(kw.value, assignments))):
            if key in keywords:
                raise TypeError(f"repeated keyword {key}")
            keywords[key] = None
    signature.bind(*([None] * count), **keywords)


# Shapes read manually at the pin. The two comprehensions iterate pairs, the
# survey loop iterates generated.values(), and adaptive pops models before
# forwarding the remaining options. Bind every distinct shape for these sites.
variants = {
    ("order:21", "cleverly.datasets.heart_failure_truth"): ("doses=(0,0)",),
    ("monthly:8", "cleverly.datasets.heart_failure_truth"): ("arms=(0,0)",),
    ("generated-outcomes:15", "cleverly.validation.refute"): (
        "declaration=dict(dummy_outcome=None)", "declaration=dict(simulated_outcome=None)"),
    ("options:10", "cleverly.AdaptiveTMLEMethod"): (
        "options={}", "options=dict(form=None)", "options=dict(force_arm=None)",
        "options=dict(working_basis=None)"),
}


def check(cells):
    names, assignments, failures = {}, {}, []
    totals = Counter(cells=len(cells))
    targets = Counter()
    for cell, text in cells:
        tree = ast.parse(text)
        for statement in tree.body:
            for node in ast.walk(statement):
                if not isinstance(node, (ast.ImportFrom, ast.Import, ast.Call)):
                    continue
                loc = f"{cell}:{node.lineno}"
                if isinstance(node, (ast.ImportFrom, ast.Import)):
                    for alias, module, name in import_names(node):
                        path = module + ("." + name if name else "")
                        totals["imports"] += 1
                        try:
                            names[alias] = path, load(module, name, alias)
                        except (ImportError, AttributeError) as exc:
                            failures.append(["import", loc, path, str(exc)])
                            names[alias] = path, None
                if not isinstance(node, ast.Call):
                    continue
                ref = direct(node.func, names)
                if ref is None:
                    continue
                alias, attrs = ref
                path, obj = names[alias]
                path = ".".join([path, *attrs])
                targets[path] += 1
                totals["calls"] += 1
                if obj is None:
                    failures.append(["blocked", loc, path])
                    continue
                try:
                    for attr in attrs:
                        obj = getattr(obj, attr)
                    sig = inspect.signature(obj)
                except (TypeError, ValueError, AttributeError) as exc:
                    failures.append(["target", loc, path, str(exc)])
                    continue
                try:
                    shapes = variants.get((loc, path))
                    if shapes:
                        for shape in shapes:
                            stmt = ast.parse(shape).body[0]
                            bind(node, sig, {**assignments, stmt.targets[0].id: stmt.value})
                        totals["manual_sites"] += 1
                        totals["manual_shapes"] += len(shapes)
                    else:
                        bind(node, sig, assignments)
                except LookupError:
                    failures.append(["dynamic", loc, path, ast.unparse(node)[:180]])
                except TypeError as exc:
                    failures.append(["binding", loc, path, str(exc)])
                else:
                    totals["bound"] += 1
                    if any(p.kind == p.VAR_KEYWORD for p in sig.parameters.values()):
                        totals["bound_var_kw"] += 1
            if isinstance(statement, ast.Assign):
                for target in statement.targets:
                    if isinstance(target, ast.Name):
                        assignments[target.id] = statement.value
                        names.pop(target.id, None)
    return totals, targets, failures


control = """from cleverly import ATE as Effect, EfaMissingExport
import cleverly as c
Effect(efa_bad=True)
c.CausalStudy()
c.EfaMissingTarget()
Effect(**dict(reference=0))
"""
counts, _, errors = check([("control", control)])
assert counts["bound"] == 1 and [e[0] for e in errors] == ["import", "binding", "binding", "target"]
print(json.dumps(dict(seed=seed, python=platform.python_version(), cleverly=cleverly.__version__,
                      package=Path(cleverly.__file__).parts[-3:], threads_one=threads,
                      controls=errors, expected="imports resolve and direct calls bind")))
summary, all_targets = Counter(), Counter()
for page, cells in examples():
    counts, targets, errors = check(cells)
    print(json.dumps(dict(page=page, **counts, exceptions=errors)))
    summary.update(counts)
    summary["pages"] += 1
    all_targets.update(targets)
assert summary["manual_sites"] == len(variants)
torch_src = Path(cleverly.__file__).parent / "learners/torch/_transformer_module.py"
module = ast.parse(torch_src.read_text(encoding="utf8"))
cls = next(n for n in module.body if isinstance(n, ast.ClassDef) and n.name == "TDTransformerModule")
init = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "__init__")
print(json.dumps(dict(total=summary, torch_init_source=ast.unparse(init.args), distinct=len(all_targets),
                      targets=dict(sorted(all_targets.items())))))
