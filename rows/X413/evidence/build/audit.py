"""Summarize the compact audit without drawing a sample. Run inside the library."""
from pathlib import Path
import collections
import json
import sys

import cleverly
from tests.caution_homes import HOMES,check_home

print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()).as_posix())
rows = {}
counts = collections.Counter()
unknown=set()
reasons=set()
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    name,records=json.loads(line)
    if name in rows:
        raise ValueError(name)
    rows[name]=records
    for estimate,status,row,reason,marks,notes in records:
        for key in (status, "row:"+row if row else None):
            if key and key not in HOMES:
                unknown.add(key)
        try:
            check_home(status,row,reason)
        except ValueError as exc:
            unknown.add(str(exc)[:110])
        reasons.add(reason)
        counts.update(item[0] for item in marks)
print(len(rows),"cases",sum(map(len,rows.values())),"estimate records",len(reasons),"distinct texts")
print("codes",sorted(counts.items()))
print("unmapped keys",sorted(unknown))
if unknown:
    raise SystemExit(1)
