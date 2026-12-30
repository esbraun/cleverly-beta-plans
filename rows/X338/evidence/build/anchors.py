"""Index the named source anchors in the plan against the pinned base."""

import ast
import re
from pathlib import Path
import cleverly

root = Path.cwd()
assert Path(cleverly.__file__).resolve().is_relative_to(root / "src")
plan = Path(__file__).parents[2] / "plan.md"
text = plan.read_text(encoding="utf8")
paths = [
    *root.glob("src/cleverly/**/*.py"),
    *root.glob("tests/**/*.py"),
    *root.glob("docs/**/*.md"),
]
cache = {}
for name, reads in re.findall(r"([\w/\-.]+\.(?:py|md)):([\d,–\-]+)", text):
    matches = [p for p in paths if p.as_posix().endswith("/" + name)]
    if len(matches) != 1:
        for folder in ("src/cleverly/longitudinal","src/cleverly","docs/technical-reference","docs/development"):
            preferred = root / folder / name
            if preferred in matches:
                matches = [preferred]
                break
    if len(matches) != 1:
        continue
    p = matches[0]
    if p not in cache:
        source = p.read_text(encoding="utf8")
        defs = (
            [
                node
                for node in ast.walk(ast.parse(source))
                if isinstance(node, (ast.FunctionDef, ast.ClassDef))
            ]
            if p.suffix == ".py"
            else []
        )
        cache[p] = source.splitlines(), defs
    lines, defs = cache[p]
    for val in re.findall(r"\d+", reads):
        i = int(val)
        owners = [node for node in defs if node.lineno <= i <= node.end_lineno]
        owner = max(owners, key=lambda n: n.lineno).name if owners else "-"
        print(
            f"{p.relative_to(root).as_posix()}:{i}",
            owner,
            lines[i - 1].strip()[:90] if i <= len(lines) else "past end",
        )
