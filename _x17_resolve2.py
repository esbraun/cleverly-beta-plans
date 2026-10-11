import re

P = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17/docs/roadmap.md"
s = open(P, encoding="utf-8").read()
pattern = re.compile(r"<<<<<<< HEAD\n(.*?)=======\n(.*?)>>>>>>> origin/agent/beta-x15\n", re.S)
blocks = list(pattern.finditer(s))
assert len(blocks) == 3
out = []
last = 0
for index, m in enumerate(blocks):
    ours, theirs = m.group(1), m.group(2)
    if index == 0:
        # X15 leaves the grid (delivered); X29 replaces X17.
        lines = [line for line in ours.splitlines(keepends=True) if "[X29]" in line]
        assert len(lines) == 1
        merged = lines[0]
    elif index == 1:
        merged = theirs
    else:
        # X15's section is gone; the X29 heading replaces X17's.
        lines = ours.splitlines(keepends=True)
        merged = lines[-1]
        assert merged.startswith("### X29."), merged
    out.append(s[last : m.start()] + merged)
    last = m.end()
out.append(s[last:])
s = "".join(out)
assert "<<<<<<<" not in s and ">>>>>>>" not in s and "=======\n" not in s
open(P, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
