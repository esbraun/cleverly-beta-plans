"""Report draw sites, without importing the test or generating data."""
import ast
from pathlib import Path
source=Path("tmle/tests/unit/test_missingness_tilt_targeted.py").read_text()
for fn in ast.walk(ast.parse(source)):
    if isinstance(fn,ast.FunctionDef):
        for call in ast.walk(fn):
            if isinstance(call,ast.Call) and ast.unparse(call.func) in {"_study_fit","study.draw_scenario"}:
                print(call.lineno,fn.name,ast.unparse(call))
