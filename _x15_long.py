import re, subprocess, sys
from pathlib import Path
sys.path.insert(0, ".")
from tests.prose import long_sentences
diff = subprocess.run(["git", "diff", "-U0", "8ca83951", "--", "docs"], capture_output=True, text=True, encoding="utf-8").stdout
added = {}
current = None
for line in diff.splitlines():
    if line.startswith("+++ b/"):
        current = line[6:]
    m = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)
    if m and current:
        start, count = int(m.group(1)), int(m.group(2) or 1)
        added.setdefault(current, set()).update(range(start, start + count))
for doc, lines in added.items():
    for line, n, text in long_sentences(Path(doc)):
        if line in lines:
            print(f"{doc}:{line} {n}w: {text}")
