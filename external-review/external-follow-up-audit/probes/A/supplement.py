"""A supplemental checks. Run from the audit directory with source root argument."""
import contextlib
import io
import json
import random
import re
import runpy
import sys
from pathlib import Path

import cleverly
import numpy as np
import pandas as pd

root = Path(sys.argv[1])
random.seed(72113)
np.random.seed(72113)
print("install", Path(cleverly.__file__).parts[-3:], cleverly.__version__, pd.__version__)
fresh = runpy.run_path(str(root / "tests/notebook_freshness.py"))
page = root / "docs/examples/learner-choice.ipynb"
cell, = [c for c in json.loads(page.read_text(encoding="utf8"))["cells"] if c["id"] == "data"]
expected = fresh["stored_cell_text"](cell["outputs"])
ns = {}
with contextlib.redirect_stdout(io.StringIO()) as stream:
    exec(compile("".join(cell["source"]), page.name, "exec"), ns)
text = stream.getvalue()
print("original reader", fresh["text_moves"](expected, text))
print("observed", text)
with pd.option_context("display.width", 160, "display.max_columns", None):
    with contextlib.redirect_stdout(io.StringIO()) as stream:
        exec(compile("".join(cell["source"]), page.name, "exec"), {})
print("expanded display", fresh["text_moves"](expected, stream.getvalue()))
expanded = stream.getvalue()
changed = expanded.replace("0.144", "8.144", 1)
assert changed != expanded and fresh["text_moves"](expanded, changed)
print("detected changed value")
import torch
print("extra", torch.__version__, torch.get_num_threads())
torch.manual_seed(72113)
source = (root / "docs/user-guide/methods-learners.md").read_text(encoding="utf8")
blocks = {source.count("\n", 0, m.start()) + 1: m[1]
          for m in re.finditer(r"^\x60{3}python\n(.*?)^\x60{3}", source, re.M | re.S)}
ns = {"__name__": "__main__"}
for line in (894, 974, 1011):
    print("starting optional block", line)
    exec(compile(blocks[line], f"methods-learners.md:{line}", "exec"), ns)
    print("completed", line)
print("expected three completions")
