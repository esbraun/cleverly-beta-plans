"""Read the diagnostic inputs from local plans objects into a new temporary directory."""

import re
import subprocess
import sys
from pathlib import Path

out = Path(sys.argv[1])
out.mkdir()
git = ["git", "--no-lazy-fetch", "-C", str(Path(__file__).resolve().parents[4])]
for f in (
    subprocess.check_output(git + ["ls-files", "rows/X334/evidence/studies-build"])
    .decode()
    .splitlines()
):
    if f.endswith(".parquet") and not re.search("([a-f0-9]{10}|small-|ablation|extension-pass)", f):
        (out / Path(f).name).write_bytes(subprocess.check_output(git + ["show", "3c116369de:" + f]))
fresh = Path(__file__).resolve().parents[2] / "evidence-review/design-2/fresh.parquet"
if fresh.is_file():
    (out / fresh.name).write_bytes(fresh.read_bytes())
else:
    print("Review fit file missing")
