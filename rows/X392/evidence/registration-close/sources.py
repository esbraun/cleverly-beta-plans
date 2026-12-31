"""Run in the library checkout, passing the replacement source tree."""

import hashlib
import json
import sys
from pathlib import Path

root = Path("tests/canonical/few_cluster_point_estimands")
manifest = json.loads((root / "manifest.json").read_bytes())
composite = manifest["composite"]
stamp = composite["replacement"]
assert stamp == composite["analysis"]["source"]
for name, digest in stamp["modules"].items():
    path = Path(sys.argv[1]) / name if name != "tests/conftest.py" else Path(name)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
print(len(stamp["modules"]), "modules verified including the checkout's tests/conftest.py")
print("replacement stamp", hashlib.sha256(json.dumps(stamp, sort_keys=True).encode()).hexdigest())
for name, digest in manifest["sha256"].items():
    with (root / name).open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == digest
print(len(manifest["sha256"]), "artifact hashes verified")
digest = hashlib.sha256((root / "manifest.json").read_bytes()).hexdigest()
log = (root / "run.log").read_text(encoding="utf8").splitlines()
ledger = (root.parent / "recorded-before.md").read_text(encoding="utf8").splitlines()
assert log[-1] == f"sha256 manifest.json: {digest}"
(row,) = [line for line in ledger if line.startswith("| `few_cluster_point_estimands` |")]
assert row.split("|")[2].strip() == f"`{digest}`"
print("log and ledger match", digest)
