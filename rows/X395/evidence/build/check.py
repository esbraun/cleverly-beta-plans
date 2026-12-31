"""Run from rows/X395 with BASE on PYTHONPATH. Keep probe inputs read-only."""

from pathlib import Path
import sys
import cleverly

out = Path(__file__).resolve().parent
home = out.parents[1] / "probes"
assert Path(cleverly.__file__).resolve().is_relative_to(home.parents[3] / "base/src")
print("BASE import verified", flush=True)
sys.path.insert(0, str(home))
for stem, target in [("revision", "revision"), ("check2", "checks2")]:
    file = home / (stem + ".py")
    source = file.read_text(encoding="utf8").split("# X334 records absent")[0]
    source = source.replace("with (p /", "with (out /").replace("with (home /", "with (out /")
    exec(compile(source, file.name, "exec"), dict(__file__=str(file), out=out))
    lines = (out / (target + ".txt")).read_text().splitlines()
    expected = (home / (target + ".txt")).read_text().splitlines()
    print(target, len(lines), len(expected), lines == expected)
    for a, b in zip(lines, expected):
        if a != b:
            print("expected", b, "got", a)
