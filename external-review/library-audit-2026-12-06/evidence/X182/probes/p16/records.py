"""X182 p16: rows that name a module-level Refusal record: import every module defining it, pick the record whose
reason text equals the row's reason cell, and compare codes."""
import csv, importlib, pkgutil, re, sys, collections
import cleverly
from cleverly._refusal import Refusal
page = open(sys.argv[1]).read().split("\n")
recs = collections.defaultdict(list)
for m in pkgutil.walk_packages(cleverly.__path__, "cleverly."):
    try: mod = importlib.import_module(m.name)
    except Exception: continue
    for k, v in vars(mod).items():
        if isinstance(v, Refusal):
            recs[k].append((m.name, v))
seen = {}
for k, lst in recs.items():
    u = {}
    for name, v in lst: u.setdefault(id(v), (name, v))
    recs[k] = list(u.values())
w = csv.writer(open(sys.argv[2], "w", newline=""))
w.writerow(["line", "record", "stated", "module", "code", "status", "reason_cell"])
n = collections.Counter()
def norm(s): return re.sub(r"[\s\\`]+", " ", s).strip().rstrip(".")
for i, line in enumerate(page, 1):
    cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
    if len(cells) < 4 or not re.fullmatch(r"`_?[A-Z][A-Z0-9_]+`", cells[0]): continue
    name = cells[0].strip("`"); stated = cells[1].strip("`"); reason = cells[3]
    cands = recs.get(name, [])
    hit = [(m, v) for m, v in cands if norm(v.condition) == norm(reason)]
    if not hit: hit = [(m, v) for m, v in cands if norm(reason)[:50] in norm(v.condition)]
    if not cands: st, m, code = "no_record", "", ""
    elif not hit: st, m, code = "text_differs", ";".join(x for x, _ in cands), ";".join(str(v.reason) for _, v in cands)
    else:
        m, v = hit[0]; code = str(v.reason)
        st = "pass" if code == stated else "wrong_code"
    n[st] += 1
    w.writerow([i, name, stated, m, code, st, reason[:120]])
print(n)
