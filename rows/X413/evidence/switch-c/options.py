import json
import re
from pathlib import Path

for p in sorted(Path("tmle/docs/examples").glob("*.ipynb")):
    groups = {}
    for c in json.loads(p.read_bytes())["cells"]:
        if c["cell_type"] != "code":
            continue
        for x in re.findall(
            r"\b(strata|cluster|weights?|missingness|repeats|n_bootstrap|save|load|retarget|replay)\s*[=(]",
            "".join(c["source"]),
        ):
            groups.setdefault(x, set()).add(c["id"])
    if groups:
        print(p.stem, *(f"{k}={','.join(sorted(v))}" for k, v in groups.items()))
