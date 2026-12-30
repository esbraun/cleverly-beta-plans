"""From either worktree, save only failure IDs and summary lines. Skip new tests on BASE."""

from pathlib import Path
import sys
import cleverly
import re

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
out = Path(__file__).parent
for arg in sys.argv[1:]:
    lines = (
        Path("../scratch", arg + ".txt").read_text(encoding="utf8", errors="replace").splitlines()
    )
    ids = [
        m[1].split(" - ")[0].split("@")[0]
        for line in lines
        if (m := re.match(r"^(?:FAILED|ERROR) (tests/.*)", line))
    ]
    print(arg, lines[-1])
    (out / (arg + "-failures.txt")).write_text("".join(i + "\n" for i in ids), newline="\n")
    with (out / "test-lines.txt").open("a", encoding="utf8", newline="\n") as f:
        print(arg, lines[-1], file=f)
