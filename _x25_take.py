import re, sys
from pathlib import Path
side = sys.argv[1]
for f in sys.argv[2:]:
    p = Path(f); s = p.read_text(encoding="utf-8")
    pat = re.compile(r"<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> agent/beta-x24\n", re.S)
    s = pat.sub(lambda m: m.group(1) if side == "ours" else m.group(2), s)
    assert "<<<<<<<" not in s and ">>>>>>>" not in s, f
    p.write_text(s, encoding="utf-8", newline="\n")
    print("resolved", f)
