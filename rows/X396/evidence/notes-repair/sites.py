"""Inventory producers, including helper returns, and every mutation of notes."""

import ast
from pathlib import Path

import cleverly
from cleverly._support import POLICY_TIE, RULE_CONDITIONS

assert Path(cleverly.__file__).resolve().parents[2] == Path.cwd()
for file in ("_estimates.py", "__init__.py"):
    print(file)
    tree = ast.parse((Path("src/cleverly/_summary") / file).read_text(encoding="utf8"))
    for node in sorted(ast.walk(tree), key=lambda x: getattr(x, "lineno", 0)):
        if isinstance(node, ast.Call):
            name = ast.unparse(node.func)
            if name in ("note", "Note"):
                print(node.lineno, name, ast.unparse(node.args[0]))
            elif name.startswith("notes.") or any(
                k.arg == "notes" for k in node.keywords
            ):
                print(node.lineno, ast.unparse(node)[:78])
        if (
            isinstance(node, ast.Name)
            and node.id == "notes"
            and isinstance(node.ctx, ast.Store)
        ):
            print(node.lineno, "notes assignment")
print("loop codes", list({POLICY_TIE: "policy_tie", **RULE_CONDITIONS}.values()))
