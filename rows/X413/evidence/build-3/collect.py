"""From tmle, archive the comparison and complete audit records in bounded LF files."""
import hashlib
from pathlib import Path

import cleverly

root = Path.cwd()
print(Path(cleverly.__file__).resolve().relative_to(root).as_posix())
source = root.parent / "scratch"
dest = Path(__file__).resolve().parent

def keep(name, saved):
    content = (source / name).read_text(encoding="utf8")
    encoded = content.encode()
    assert len(encoded) < 1_000_000
    (dest / saved).write_bytes(encoded)
    print(saved, len(content.splitlines()), hashlib.sha256(encoded).hexdigest())
    return encoded

for mode, suffix in (("compact", "-identity"), ("grid", "-identity")):
    before = keep(f"{mode}-base.jsonl", f"{mode}-base.jsonl")
    after = keep(f"{mode}-tmle{suffix}.jsonl", f"{mode}-build.jsonl")
    assert before == after
    keep(f"{mode}-base{'-verified' if mode == 'grid' else ''}.txt", f"{mode}-base.txt")
    keep(f"{mode}-tmle{suffix}.txt", f"{mode}-build.txt")

audit = (source / "readings3identity.jsonl").read_text(encoding="utf8").splitlines()
assert len(audit) == 653
for part, lines in enumerate((audit[:130], audit[130:253], audit[253:453], audit[453:]), 1):
    data = ("\n".join(lines) + "\n").encode()
    assert len(data) < 1_000_000
    (dest / f"readings-{part}.jsonl").write_bytes(data)
    print("readings", part, len(lines), len(data))
for name, path in (
    ("pairs-identity", "pairs"), ("audit3identity", "audit"),
    ("compare-tmle-identity", "compare"), ("inv3", "inventory"),
    ("reachfinal", "reach"), ("dose3", "dose"), ("score3", "score"),
):
    keep(name + ".txt", path + ".txt")


base_extra = keep("extra-base.jsonl", "extra-base.jsonl")
assert base_extra == keep("extra-tmle-identity.jsonl", "extra-build.jsonl")
keep("extra-tmle-identity.txt", "extra-build.txt")
keep("extra-base-verified.txt", "extra-base.txt")
keep("additional-tmle-identity.txt", "additional.txt")

