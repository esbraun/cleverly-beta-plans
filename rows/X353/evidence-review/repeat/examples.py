"""Run the small fixed examples in one interpreter, sequentially."""
import runpy
from pathlib import Path
from revision import rev

root = Path(__file__).parent
for name in ["gap", "routes353"]:
    print(rev, name, flush=True)
    runpy.run_path(str(root / (name + ".py")))
