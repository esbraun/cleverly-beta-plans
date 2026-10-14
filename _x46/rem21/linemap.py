"""Map a file:line at bb7a0ce to 300df99 through the diff hunks. Usage: linemap.py path N [N...]"""
import re, subprocess, sys
REPO = "/home/claude/cleverly-tmle"
def hunks(path):
    out = subprocess.run(["git", "-C", REPO, "diff", "-U0", "bb7a0ce", "300df99", "--", path],
                         capture_output=True, text=True).stdout
    hs = []
    for m in re.finditer(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", out, re.M):
        a, b, c, d = int(m[1]), int(m[2] or 1), int(m[3]), int(m[4] or 1)
        hs.append((a, b, c, d))
    return hs
def map1(hs, n):
    shift = 0
    for a, b, c, d in hs:
        start = a if b else a + 1   # b == 0: insertion after line a
        if n < start: break
        if b and n < a + b: return f"{n}->changed(hunk {a},{b})"
        shift = (c + d) - (a + b) if b else (c + d) - (a + 1) + 1 - 1 + 0
        shift = (c + (d if d else 0)) - (a + b) if b else c + d - a - 1
    return n + shift
if __name__ == "__main__":
    hs = hunks(sys.argv[1])
    print(sys.argv[1], [map1(hs, int(x)) for x in sys.argv[2:]])
