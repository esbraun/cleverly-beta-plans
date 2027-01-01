"""Inventory interval and SE readers in study code, including implicit refusals."""

import ast
from pathlib import Path
import re

for path in sorted(Path("tests/studies").rglob("*.py")):
    source = path.read_text(encoding="utf8")
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.FunctionDef):
            continue
        body = ast.unparse(node)
        access = sorted(
            set(
                re.findall(
                    r"\.(ci|std_error|plugin_interval|supplies_inference|pvalue)\b|\b(reported_inference|study_inference|replicate_row)\(",
                    body,
                )
            )
        )
        status = re.search(
            r"\b(inference|supplies_inference|inference_status|withheld|status)\b", body
        )
        raises = [str(stmt.lineno) for stmt in ast.walk(node) if isinstance(stmt, ast.Raise)]
        if access or (status and raises):
            print(
                f"{path.as_posix()}:{node.lineno} {node.name}",
                ",".join(a + b for a, b in access) or "-",
                "status" if status else "-",
                ",".join(raises) or "-",
            )
