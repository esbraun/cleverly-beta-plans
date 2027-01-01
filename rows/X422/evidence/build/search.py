"""List direct references in unit tests and select related checks by their node names."""
from pathlib import Path
import re
import ast
pattern = re.compile(r"AdaptiveIPTW|adaptive_iptw|\b_iptw\b|fit_iptw|estimator_invariances|adaptive-iptw")
for path in sorted(Path("tests/unit").glob("test_*.py")):
    text = path.read_text()
    if not pattern.search(text):
        continue
    names = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            if pattern.search("\n".join(text.splitlines()[start-1:node.end_lineno])):
                names.append(node.name)
    print(path, *names)
