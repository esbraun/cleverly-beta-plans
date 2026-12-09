"""X182 p16: static refusal sites in src/cleverly: (file, line, code, statement text, function text)."""
import ast, json, pathlib, sys
ROOT = pathlib.Path(sys.argv[1]); out = open(sys.argv[2], "w")
CODES = {"INVALID_DECLARATION","DIFFERENT_ESTIMAND","IMPLEMENTATION_GAP","INFERENCE_GAP","API_REDIRECTION"}
n = 0
for p in sorted((ROOT / "src/cleverly").rglob("*.py")):
    src = p.read_text(); tree = ast.parse(src); lines = src.split("\n")
    parents = {}
    for node in ast.walk(tree):
        for ch in ast.iter_child_nodes(node): parents[ch] = node
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and node.attr in CODES and isinstance(node.value, (ast.Name, ast.Attribute)) and getattr(node.value, "id", getattr(node.value, "attr", "")) == "RefusalReason":
            stmt = node; fn = None
            while stmt in parents and not isinstance(stmt, ast.stmt): stmt = parents[stmt]
            f = stmt
            while f in parents and not isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)): f = parents[f]
            fn = f if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) else None
            seg = "\n".join(lines[stmt.lineno-1: stmt.end_lineno])
            fseg = "\n".join(lines[fn.lineno-1: fn.end_lineno]) if fn else seg
            out.write(json.dumps({"file": str(p.relative_to(ROOT)), "line": node.lineno, "code": node.attr.lower(), "stmt": seg, "fn": fseg[:20000], "fname": fn.name if fn else ""}) + "\n"); n += 1
print(n)
