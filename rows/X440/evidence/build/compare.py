from pathlib import Path

root = Path(__file__).parent


def records(name):
    return {
        tuple(s.split()[:3]): s.split()[3:]
        for s in (root / name).read_text().splitlines()
        if s.startswith(("BITS ", "FULL "))
    }


a, b = records("base.txt"), records("build.txt")
assert a.keys() == b.keys()
for k, v in a.items():
    labels = (
        "estimates curves warnings count frame summary".split()
        if k[0] == "BITS"
        else ["regimen_fit"]
    )
    diff = [n for n, x, y in zip(labels, v, b[k], strict=True) if x != y]
    print(*k, diff or "equal")
assert a == b
