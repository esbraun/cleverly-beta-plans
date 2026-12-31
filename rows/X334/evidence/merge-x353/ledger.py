from pathlib import Path
from collections import Counter
ledger=Path("tests/canonical/recorded-before.md")
def rows(t):
    lines=[l for l in t.splitlines() if l.startswith("| `")]
    keys=[l.split("|")[1].strip() for l in lines]
    assert len(set(keys))==len(lines)
    return dict(zip(keys,lines))
a,b=[rows((Path("..")/name/ledger).read_text(encoding="utf8")) for name in ("before","main")]
t=ledger.read_text(encoding="utf8")
m=rows(t)
assert m.keys()==a.keys()|b.keys()
print(len(a),len(b),len(m))
for k,row in m.items():
    if row not in (a.get(k),b.get(k)):
        print(k,row)
    for source in (a,b):
        if k in source and not (source is a and k=='`projection_methods`'):
            assert row.split("|")[:4]==source[k].split("|")[:4]
            assert not Counter(source[k].replace(";"," ").replace("."," ").split())-Counter(row.replace(";"," ").replace("."," ").split()),k

from tests.canonical.recorded_before import dated
from tests.canonical.reruns_pending import pending
assert len(dated())==len(m)
assert not set(dated())&set(pending())
assert all(r.current for r in dated().values())
print("All pins current, no pending overlap")
