"""Verify all offline warning inputs and all missing-file paths against BASE."""
from pathlib import Path
from collections import Counter
import re

counts = Counter()
sources = set()
for raw in Path("site.log").read_text().splitlines():
    line = re.sub(r"\x1b\[[0-9;]*m", "", raw)
    if "WARNING:" in line:
        filename, message = line.split(":docstring of ", 1)
        relative = Path(filename).relative_to(Path("tmle").resolve())
        assert relative.parts[0] in {"src", ".venv"}
        if relative.parts[0] == "src":
            assert Path("base", relative).read_bytes() == Path("tmle", relative).read_bytes()
        sources.add(relative)
        counts[message.split("WARNING: ")[1]] += 1
print(len(sources), "unchanged or shared source files")
for name, n in sorted(counts.items()):
    print(n, name)
for log in ("static", "design"):
    data = Path(log + ".log").read_text()
    for filename in sorted(set(re.findall(r"tests/canonical/[\w/-]+\.(?:parquet|csv\.gz)", data))):
        assert all(not Path(tree, filename).exists() for tree in ("base", "tmle"))
        print(log, "absent in both", filename)
