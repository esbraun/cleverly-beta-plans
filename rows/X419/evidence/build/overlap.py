"""Compare function bodies against the merge base on just the touched Python paths."""

import ast, subprocess
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def functions(text):
    tree = ast.parse(text)
    lines = text.splitlines()
    result = {}

    def visit(node, scope=""):
        for f in node.body:
            if isinstance(f, ast.ClassDef):
                visit(f, scope + f.name + ".")
            if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
                result[scope + f.name] = lines[f.lineno - 1 : f.end_lineno]

    visit(tree)
    return result


for branch in ("codex/x374", "codex/x413-repair"):
    rev = "origin/" + branch
    start = git("merge-base", "HEAD", rev)
    print(branch, git("rev-parse", rev), "from", start, flush=True)
    for name, ours in [
        ("tmle.py", ["TMLE._fit_single", "TMLE._warn_on_zero_arm_probability"]),
        ("two_phase.py", ["fit_two_phase"]),
    ]:
        p = "src/cleverly/estimators/" + name
        if not git("diff", "--name-only", start, rev, "--", p):
            print(p, "unchanged")
            continue
        before, after = [functions(git("show", v + ":" + p)) for v in [start, rev]]
        changed = {
            k for k in before.keys() | after.keys() if before.get(k) != after.get(k)
        }
        print(
            name,
            "overlap",
            sorted(changed.intersection(ours)),
            "changed",
            sorted(changed),
        )
