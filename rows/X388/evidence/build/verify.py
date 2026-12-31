"""Check the two failure sets, byte records, bounds and saved output paths."""

import json
import re
from pathlib import Path
import numpy as np

root = Path(__file__).parent
workspace = Path.cwd().parent
for path in root.glob("*.txt"):
    text = path.read_text(encoding="utf8")
    for prefix in (
        str(workspace) + "\\",
        str(workspace).replace("\\", "/") + "/",
        str(workspace).replace("\\", "\\\\") + "\\\\",
    ):
        text = text.replace(prefix, "")
    text = re.sub(r"\b[A-Z]:[\\/]Python\d+[\\/]", "", text)
    path.write_text(text, encoding="utf8", newline="\n")

log = []


def record(*parts):
    line = " ".join(map(str, parts))
    log.append(line)
    print(line)


def failed(name):
    return set(re.findall("^FAILED (.+)$", (root / f"{name}.txt").read_text(), flags=re.M))


for name in ("near", "static"):
    actual, base = failed("tmle-" + name), failed("base-failed" + name)
    record(name, "failures", len(actual), len(base), "only on change", sorted(actual - base))
    assert actual == base


def read(tree, key):
    return json.loads((root / f"{tree}-{key}.json").read_text())


a, b = read("tmle", "bytes"), read("base", "bytes")
assert a == b
record(
    "matches", len(a), "including", sum("/draws/" in name for name in a), "surviving draw vectors"
)
for seed in ("388", "398", "405"):
    old, new = (read(t, "reports")[seed] for t in ("base", "tmle"))
    assert old["kept"] == new["kept"]
    record(
        seed,
        "survivors",
        len(old["kept"]),
        "failures",
        old["failed"],
        new["failed"],
        "intervals",
        old["ci"],
        new["ci"],
    )
new, base = (np.asarray(read(t, "moves")) for t in ("tmle", "base"))
diff = new - base
diff[:, 1] += new[:, 0] * diff[:, 3]
record("refinements", len(new), "maximum mapped movement", np.max(abs(diff[:, 1:]), axis=0))
assert np.max(abs(diff)) < 2e-9
mutants = (root / "mutations.txt").read_text().splitlines()
assert all("mutant FAIL" in line and "restored" in line for line in mutants)
record("mutants caught", len(mutants))
assert (root / "options.txt").read_text().count(" PASS") == 48
record("option combinations", 48)
for path in root.iterdir():
    assert path.stat().st_size < 1000000, path
    assert b"\r" not in path.read_bytes(), path
record("evidence LF, each file below 1 MB")
(root / "verify.txt").write_text("\n".join(log) + "\n", encoding="utf8", newline="\n")
