"""Run on BASE. stdout is a rebuildable worksheet. Optional argument is a candidate tree."""
import csv
import re
from hashlib import sha256
import json
import sys
import time
from collections import Counter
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
direct=set()
pattern=r"\b_support(?:_families|_rows|_folds)?\b|\.support\b|POINT_ESTIMAND_FLOORS|support_dispositions"

homes = {r.slug:r.document for r in records}
assert len(homes)==len(records)
counts = Counter()
expected = Counter()
source={}
raw={page:[] for page in homes.values()}
seen = set()
red = []
changed = []
def add(slug,kind,*data):
    page = homes[slug]
    assert (c.ROOT/page).is_file()
    key = json.dumps([page,slug,kind,*data],ensure_ascii=False)
    counts[kind] += 1
    token=sha256(key.encode()).hexdigest()[:20]
    expected[page,token] += 1
    if kind=="failed":
        raw[page].append(key)
    source[token]=(kind,data)
    print(key)

for r in records:
    tables = c.frames(r)
    rr = c.red_rows(r,tables)
    red.extend(rr)
    for x in rr:
        k=x.key
        assert k not in seen
        seen.add(k)
        add(r.slug,"red",k.kind,k.key,x.role,x.fails_by,x.measured,c.OWNERS.get(k))
    for module in (r.runner_module,r.properties_module):
        if module:
            path=c.ROOT/(module.replace(".","/")+".py")
            if path.is_file() and re.search(pattern,path.read_text()):
                direct.add(r.slug)
    c.package_floor=historical
    moved = rr!=c.red_rows(r,tables)
    c.package_floor=old
    for name in [*c.FRAMES.values(),"summary.csv","point-floors.csv","manifest.json"]:
        p = r.artifact(name)
        if p.exists() and len(sys.argv)>1:
            q = Path(sys.argv[1])/p.relative_to(c.ROOT)
            moved |= p.read_bytes()!=q.read_bytes()
    for name,t in tables.items():
        counts["rows"] += len(t)
        if name in c.FRAMES and len(t):
            p = r.artifact(c.FRAMES[name])
            for i,row in enumerate(csv.DictReader(p.open()),2):
                if any(row.get(k)=="False" for k in ("passed","property_passed")):
                    add(r.slug,"failed",p.name,i,
                        "/".join(row[k] for k in ("implementation","scenario","estimand",
                                                   "property","cell") if k in row),
                        row.get("role"),row.get("passed"),row.get("property_passed"))
    if moved:
        changed.append(r.slug)
    for i,z in enumerate(tables["performance"].itertuples(),2):
        print(json.dumps([r.document,r.slug,"scored",i,z.implementation,z.scenario,z.estimand,bool(z.passed)]))
assert set(d.DISPOSITIONS)<=seen
for k,v in d.DISPOSITIONS.items():
    add(k.slug,"decision",k.kind,k.key,v.row,v.kinds,v.limit)
for row in s.POINT_ROWS+s.LONGITUDINAL_ROWS:
    for kind,values in (("limit",row.limits),("shortfall",row.shortfalls)):
        for i,value in enumerate(values):
            slug=next((k.slug for k,v in d.DISPOSITIONS.items() if v.row==row.id and v.limit==value),row.evidence[0])
            if str(value).startswith("X238-"):
                slug="clustered-site-composition"
            if str(value).startswith("composite-high-arm"):
                slug="composite-missing-drtmle"
            add(slug,kind,row.id,i,value,row.evidence)
ledger = [x for x in red if x.key not in c.ACCEPTED_BY_EXCEPTION or x.key in c.OWNERS]
assert c.published()["red-cells"]==[c.render_red_cells(ledger,c.OWNERS,records)]
def check(actual):
    assert actual==expected
assert not changed,changed
assert len(source)==sum(expected.values())
for kind in ("red","failed","limit"):
    bad=expected.copy()
    bad[next(k for k in bad if source[k[1]][0]==kind)]-=1
    try:
        check(bad)
    except AssertionError:
        continue
    raise AssertionError(kind)
if len(sys.argv)>1:
    actual=Counter()
    for page in set(homes.values()):
        p=Path(sys.argv[1])/page
        text=p.read_text()
        if raw[page]:
            q=p.with_suffix(".failures.txt")
            assert q.name in text and q.read_text().splitlines()==raw[page]
            for key in raw[page]:
                actual[page,sha256(key.encode()).hexdigest()[:20]]+=1
        for line in text.splitlines():
            for token in re.findall(r"<!-- x414 ([0-9a-f]{20}) -->",line):
                kind,data=source[token]
                visible=line.split("<!--")[0].strip()
                assert len(visible)>12 and kind!="failed"
                if kind=="red":
                    assert all(str(v) in visible for v in data if v is not None)
                actual[page,token]+=1
    check(actual)
print("direct",len(direct),sorted(direct),file=sys.stderr)
print(len(records),counts,"published",len(ledger),"floors",len(first),"moved",len(changed),
      "controls 3","CPU",time.process_time(),file=sys.stderr)
