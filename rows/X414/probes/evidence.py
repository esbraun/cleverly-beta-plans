"""One-off BASE audit. Optional argument is the candidate library root."""
import json
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from tests.studies.evidence import red_cells as c, support_dispositions as d
from cleverly import _support_rows as s

from tests.studies import few_cluster_floor as floor, few_cluster_point_estimands as point
from cleverly import _inference_status as status

records = c.registered()
old = c.package_floor
first, last = point.registered_floors(), point.recorded_floors()
assert first.keys()==last.keys()
def historical(f,k,design=None):
    if design is not None:
        return old(f,k,design)
    broad = max(floor.POINT_CONTRAST_FLOORS_BEFORE_L[f],first[f,"ate"],last[f,"ate"])
    return 40 if (f,k) in status._UNMEASURED_POINT_ENTRIES else max(broad,first[f,k],last[f,k])
for f,k in first:
    assert historical(f,k)==old(f,k)

homes={r.slug:r.document for r in records}
texts=defaultdict(list)
def add(text,slug,kind,*source):
    if text:
        assert (c.ROOT/homes[slug]).is_file()
        texts[text].append((kind,slug,*source))

for k,v in d.DISPOSITIONS.items():
    for kind,text in [("decision",d.DECISIONS.get(k)),("scope",d.NO_SHORTFALL.get(k)),
                      ("disposition",v.limit),("choice",v.disposition)]:
        add(text,k.slug,kind,k.kind,k.key,v.row,v.kinds)
for owner,text in d.FLAGGED_EXPERIMENTAL.items():
    for key in c.CLAIMS[owner]:
        add(text,key.slug,"flag",owner,key.kind,key.key)
for row in s.POINT_ROWS+s.LONGITUDINAL_ROWS:
    for text in row.limits:
        slug=next((x for x in row.evidence if x in text),row.evidence[0])
        add(text,slug,"limit",row.id,row.evidence)
    for kind,text in row.shortfalls:
        add(text,row.evidence[0],"shortfall",row.id,kind)
counts=Counter()
pages=set()
for text,refs in texts.items():
    counts.update(set(x[0] for x in refs))
    slug=refs[0][1]
    if text.startswith("X238-"):
        slug="clustered-site-composition"
    if text.startswith("composite-high-arm"):
        slug="composite-missing-drtmle"
    page=homes[slug]
    reason=""
    if refs[0][0]=="choice":
        reason="Label only. The keyed verdict and any separate restriction remain."
    if refs[0][0]=="decision" and "F27" not in text:
        reason="Old display instruction only. Keep withholding and the linked measured result."
    if not reason:
        pages.add(page)
    print(json.dumps([page,reason,text,refs],ensure_ascii=False))
print(counts,len(texts),len(pages),file=sys.stderr,flush=True)
assert counts["limit"]==402 and counts["shortfall"]==5
assert sum(x[0]=="limit" for refs in texts.values() for x in refs)==1300

rows=[]
total=0
for r in records:
    tables=c.frames(r)
    total+=sum(map(len,tables.values()))
    rr=c.red_rows(r,tables)
    rows.extend(rr)
    c.package_floor=historical
    assert rr==c.red_rows(r,tables),r.slug
    c.package_floor=old
    if len(sys.argv)>1:
        for name in (*c.FRAMES.values(),"summary.csv","point-floors.csv","manifest.json"):
            p=r.artifact(name)
            if p.exists():
                assert p.read_bytes()==(Path(sys.argv[1])/p.relative_to(c.ROOT)).read_bytes()

keys={x.key for x in rows}
assert len(keys)==len(rows)==1073 and d.DISPOSITIONS.keys()<=keys
ledger=[x for x in rows if x.key not in c.ACCEPTED_BY_EXCEPTION or x.key in c.OWNERS]
exception=c.RedKey("adaptive-tmle-selective","truth","cleverly-adaptive-tmle-selective/s6_cv/psi")
assert keys-{x.key for x in ledger}=={exception}
print(next(x for x in rows if x.key==exception),file=sys.stderr)
expected=[c.render_red_cells(ledger,c.OWNERS,records)]
def check(page):
    assert c.published(page)["red-cells"]==expected
    text=" ".join(page.read_text().split())
    assert re.search(r"accepted by a named exception.{0,180}`s6_cv` truth row of .{0,100}adaptive-tmle-selective\.md",text)
check(c.PAGE)
if len(sys.argv)>1:
    page=Path(sys.argv[1])/c.PAGE.relative_to(c.ROOT)
    check(page)
    assert exception.key in page.read_text()
print(len(records),total,len(first),"moved 0",len(ledger),"+ 1",time.process_time(),file=sys.stderr)
