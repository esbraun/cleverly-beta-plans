"""Check the evidence transfer against the pinned text list and both checkouts."""
import json
from pathlib import Path
from collections import Counter
import re
root=Path(__file__).parent
data=list(map(json.loads,(root/'texts.jsonl').read_text().splitlines()))
homes=list(map(json.loads,(root/'placement.jsonl').read_text().splitlines()))
assert len(data)==len(homes)==425
actions=Counter()
keys=set()
for i,(old,reason,source,refs) in enumerate(data):
    n,path,s=homes[i]
    assert n==i
    for r in refs:
        if r[0] in ('decision','choice','disposition','scope'):keys.add(tuple(r[1:4]))
    if reason:
        assert reason==s
        actions['display']+=1
        continue
    if s.startswith('Combined with '):
        j=int(s.split()[-1])
        _,path,s=homes[j]
        actions['combined']+=1
    else:actions['placed']+=1
    page=(Path('tmle')/path).read_text()
    assert s in ' '.join(page.split()),(i,s)
    assert page.count('## Scope of the checks')==1
    for link in re.findall(r'\]\(([^)]+)\)',s):
        if not link.startswith("https:"):
            assert (Path('tmle')/path).parent.joinpath(link.split('#')[0]).exists()
print(actions,len(keys),'disposition keys')
