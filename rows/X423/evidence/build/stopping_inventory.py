"""Static registration audit for the additional declared-rule routes."""
from pathlib import Path
from tests.studies.evidence.registry import registered
import re
root=Path("tmle")
for entry in registered():
    paths=[root/m for m in entry.modules if m.startswith("tests/") and m.endswith(".py") and "/evidence/" not in m]
    stopping=[]; weights=[]
    for path in paths:
        text=path.read_text()
        if re.search(r"""['"](?:scaled_var|sample_size)['"]|\bstopping\s*=""",text):stopping.append(path.name)
        if re.search(r"""['"](?:weights|replicate_variance|replicates)['"]\s*[:\]]|\b(?:weights|replicate_variance|replicates)\s*=""",text):weights.append(path.name)
    if stopping:print(entry.slug,','.join(stopping),','.join(weights))
