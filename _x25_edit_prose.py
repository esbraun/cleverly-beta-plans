import json
from pathlib import Path

p = Path("docs/examples/longitudinal-tmle.ipynb")
s = p.read_text(encoding="utf-8")
old = '''    "on another law. A review probe,\\n",'''
new = '''    "on another law.\\n",
    "\\n",
    "A review probe,\\n",'''
assert s.count(old) == 1
s = s.replace(old, new)
json.loads(s)
p.write_text(s, encoding="utf-8", newline="\n")

p = Path("docs/technical-reference/longitudinal-tmle.md")
s = p.read_text(encoding="utf-8")
old = """Theorem 3, page 853. Theorem 3 takes $n$ iid units and a random partition of them. Take the unit to
be the cluster"""
new = """Theorem 3, page 853. Theorem 3 takes $n$ iid units and a random partition of them.

Take the unit to be the cluster"""
assert s.count(old) == 1
s = s.replace(old, new)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
