"""Inspect which policy inputs the two special estimators keep. No fits or draws."""
import ast
from pathlib import Path

src=Path("src/cleverly/estimators")
for path,func in [("atmle_result.py","fit_trial_effect"),("_mediation_targeting.py","_block_record")]:
    source=(src/path).read_text(encoding="utf-8")
    body=next(node for node in ast.walk(ast.parse(source)) if isinstance(node,ast.FunctionDef) and node.name==func)
    print(func)
    for line in source.splitlines()[body.lineno-1:body.end_lineno]:
        if any(word in line for word in ("psi=fit","influence_curve=fit","fit.std_error","continuous=True","return PolicyRecord")):
            print(line.strip())
