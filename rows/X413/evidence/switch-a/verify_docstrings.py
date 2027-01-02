"""Compare the last documentation edit with the first step 7 checkpoint."""

import ast
from pathlib import Path
import subprocess


def body(text):
    parsed = ast.parse(text)
    for node in ast.walk(parsed):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)):
            if ast.get_docstring(node) is not None:
                node.body[0].value.value = ""
    return ast.dump(parsed)


before = "4c058744f"
files = subprocess.check_output(
    ["git", "diff", "--name-only", before, "--", "src"], text=True
)
for name in files.splitlines():
    original = subprocess.check_output(["git", "show", before + ":" + name], text=True)
    expected = original.replace(
        "experimental: an in-sample fit; {theorem}",
        "This fit used the same rows. {theorem}",
    )
    assert body(expected) == body(Path(name).read_text()), name
print(
    len(files.splitlines()),
    "source files agree outside docstrings and one warning string",
)
