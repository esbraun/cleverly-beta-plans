"""Save short UTF-8 LF copies of the rehearsal and check results. Run at workspace root."""

from pathlib import Path

here = Path(__file__).resolve().parent
tmp = Path("tmp")
dev = Path("scratch/smoke3")


def read(p):
    raw = p.read_bytes()
    return raw.decode("utf16" if raw.startswith(b"\xff\xfe") else "utf-8-sig").replace(
        "\r\n", "\n"
    )


def save(name, s):
    assert len(s.encode()) < 1_000_000 and str(Path.cwd()).lower() not in s.lower()
    (here / name).write_text(s, encoding="utf8", newline="\n")


for tag in (
    "cmp2base",
    "cmp2tmle",
    "mut4",
    "studies",
    "df",
    "results",
    "break_closed",
    "break_worker",
    "break_comparator",
    "review_leaf",
    "review_link",
    "table_named",
    "table_test",
    "options",
):
    save(tag + ".out", read(tmp / (tag + ".txt")))
save(
    "review_table.out",
    "".join(read(tmp / (tag + ".out")) for tag in ("iterated_mean", "hazard")),
)
red = read(tmp / "red2.txt").splitlines()
save(
    "red.out",
    "\n".join(
        [l.split(" - ")[0] for l in red if l.startswith("FAILED tests/")] + [red[-1]]
    )
    + "\n",
)
checks = []
for tag in (
    "static1.log",
    "near1.log",
    "basefail.log",
    "repair1.log",
    "lint2.txt",
    "format2.txt",
    "mypy2.txt",
    "mypy3.txt",
    "docs.txt",
    "impact2.txt",
):
    checks.append(tag + "  " + read(tmp / tag).strip().splitlines()[-1])
save("checks.out", "\n".join(checks) + "\n")
for p in sorted(dev.glob("*.json")):
    if (
        p.name.startswith("A-")
        or p.name.endswith("-comparison.json")
        or p.name == "summary.json"
    ):
        save("dev-" + p.name, read(p))
for p in sorted(dev.glob("*.exit")):
    assert read(p).strip().endswith(",0]")
save(
    "dev.out",
    read(tmp / "smoke3.log")
    + "".join(
        p.stem + " " + read(p).strip().splitlines()[-1] + "\n"
        for p in sorted(dev.glob("A-*.log"))
    ),
)
print("Archived", len(list(dev.glob("*.exit"))), "successful development exits")
