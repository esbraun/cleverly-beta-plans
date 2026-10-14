"""Re-anchor X46-plan.md code locators from bb7a0ce to 300df99. Prints each change; writes in place with --write."""
import re, sys
sys.path.insert(0, ".")
from linemap import hunks, map1
PLAN = "/home/claude/cleverly-beta-plans/X46-plan.md"
CHANGED = {"estimator.py": "src/cleverly/longitudinal/estimator.py", "study.py": "src/cleverly/study.py",
           "tmle.py": "src/cleverly/estimators/tmle.py", "_inference_status.py": "src/cleverly/_inference_status.py",
           "weighting.py": "src/cleverly/data/weighting.py", "base.py": "src/cleverly/estimators/base.py"}
H = {k: hunks(v) for k, v in CHANGED.items()}
FORCE = {295: "estimator.py", 297: "study.py"}
SKIP_LINES = {671, 672, 684}   # docs rows, by hand
tok = re.compile(r"`(?:([A-Za-z0-9_./-]+\.(?:py|md|R)))?(:?)(\d{2,5})(?:-(\d+))?`|`([A-Za-z0-9_./-]+\.(?:py|md|R))`")
lines = open(PLAN).read().split("\n")
log = []
for i, line in enumerate(lines, 1):
    if i in SKIP_LINES or i > 748:   # leave the rev 2 remediation log as written
        continue
    last = None
    def sub(m):
        global last
        if m.group(5):
            last = m.group(5).split("/")[-1]; return m.group(0)
        f, colon, a, b = m.group(1), m.group(2), m.group(3), m.group(4)
        if f:
            last = f.split("/")[-1]
            key = last
        else:
            if colon: return m.group(0)
            key = FORCE.get(i, last)
        if key not in H: return m.group(0)
        na = map1(H[key], int(a)); nb = map1(H[key], int(b)) if b else None
        if isinstance(na, str) or isinstance(nb, str):
            log.append(f"{i}: {m.group(0)} FLAG {na} {nb}"); return m.group(0)
        new = f"`{(f + ':') if f else ''}{na}{('-' + str(nb)) if b else ''}`"
        if new != m.group(0): log.append(f"{i}: {m.group(0)} -> {new}")
        return new
    lines[i - 1] = tok.sub(sub, line)
print("\n".join(log))
if "--write" in sys.argv:
    open(PLAN, "w").write("\n".join(lines))
