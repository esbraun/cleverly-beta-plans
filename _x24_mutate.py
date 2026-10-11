"""X24 mutation proofs: apply one textual mutation, run the named tests, restore, verify hash.

Usage: python _x24_mutate.py <name>   (run from the worktree root, one process at a time)
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

BACKUP = Path(__file__).parent / "_x24_backup"
MUTATIONS = json.loads((Path(__file__).parent / "_x24_mutations.json").read_text(encoding="utf-8"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(name: str) -> int:
    spec = MUTATIONS[name]
    path = Path(spec["file"])
    original = path.read_bytes()
    before = sha(path)
    text = original.decode("utf-8")
    if text.count(spec["old"]) != 1:
        print(f"{name}: pattern found {text.count(spec['old'])} times; abort")
        return 2
    path.write_bytes(text.replace(spec["old"], spec["new"]).encode("utf-8"))
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-x", *spec["tests"]],
            capture_output=True,
            text=True,
        )
    finally:
        path.write_bytes(original)
    assert sha(path) == before, "restore failed"
    tail = "\n".join(result.stdout.strip().splitlines()[-3:])
    verdict = "KILLED" if result.returncode != 0 else "SURVIVED"
    print(f"{name}: {verdict}\n{tail}")
    return 0 if verdict == "KILLED" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
