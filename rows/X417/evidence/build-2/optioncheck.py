from pathlib import Path
from ast import literal_eval

root = Path(__file__).parent


def rows(tree):
    for line in (root / f"{tree}-options.txt").read_text().splitlines():
        kind, opt, boot, ok, bits, held = line.split(" ", 5)
        assert ok == "ok", line
        yield (kind, opt, boot, bits), set(literal_eval(held))


added = 0
for n, ((k, old), (j, new)) in enumerate(
    zip(rows("base"), rows("tmle"), strict=True), 1
):
    assert k == j and old <= new
    added += len(new - old)
    print(*k[:3], sorted(new - old))
assert n == 30
print(n, "pairs, no reopening,", added, "new withholdings")
