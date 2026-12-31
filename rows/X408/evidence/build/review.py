"""From workspace root on BASE. Run one review program with its original arguments."""

import sys
import types
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.append(str(root / "probes"))
if sys.argv[1] != "r_leaf.py":
    import proto
import cleverly

assert Path(cleverly.__file__).resolve().is_relative_to(Path("base/src").resolve())
print(Path(cleverly.__file__).relative_to(Path.cwd()).as_posix())
for sibling in ("independent-plan-review", "probes", "evidence"):
    sys.path.append(str(root / sibling))
if sys.argv[1] != "r_leaf.py":
    # The original probe asserts its worktree directory by name.
    p = root / "probes/repro.py"
    repro = sys.modules["repro"] = types.ModuleType("repro")
    repro.__file__ = str(p)
    exec(
        compile(p.read_text().replace('"tmle/src"', '"base/src"'), p.name, "exec"),
        vars(repro),
    )
script = root / "independent-plan-review" / sys.argv.pop(1)
assert script.name in {"r_leaf.py", "r_link.py", "r_table.py"}
sys.argv[0] = str(script)
src = script.read_text(encoding="utf8").replace(
    "/tmp/evidence/", (root / "evidence").as_posix() + "/"
)
exec(
    compile(src, script.name, "exec"), {"__file__": str(script), "__name__": "__main__"}
)
