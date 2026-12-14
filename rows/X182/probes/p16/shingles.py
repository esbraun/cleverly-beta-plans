"""X182 p16: tie open rows by 5-word shingles shared between the row's prose cells and refusal messages
(runtime captures) or src refusal statements; records the codes of the best-matching message."""
import csv, json, glob, re, sys, collections
page = open(sys.argv[1]).read().split("\n")
rows = [x for x in csv.DictReader(open(sys.argv[2])) if x["tie"].startswith("open")]
def words(s): return re.findall(r"[a-z0-9_]+", s.lower())
def sh(s, k=5):
    w = words(s); return {" ".join(w[i:i+k]) for i in range(len(w)-k+1)}
msgs = {}
for f in glob.glob(sys.argv[3] + "/*.jsonl"):
    for l in open(f):
        c = json.loads(l); msgs.setdefault(c["msg"], (c["code"], "test:" + (c["test"] or "")))
for l in open(sys.argv[4]):
    s = json.loads(l)
    lits = " ".join(re.findall(r'"((?:[^"\\]|\\.)*)"', s["stmt"]))
    msgs.setdefault(lits, (s["code"], f'src:{s["file"]}:{s["line"]}'))
idx = collections.defaultdict(set)
keys = list(msgs)
for i, m in enumerate(keys):
    for x in sh(m): idx[x].add(i)
w = csv.writer(open(sys.argv[5], "w", newline=""))
w.writerow(["line", "section", "stated", "best_code", "hits", "where", "status", "msg"])
n = collections.Counter()
for r in rows:
    cells = [c for c in re.split(r"(?<!\\)\|", page[int(r["line"])-1].strip().strip("|"))]
    prose = " ".join(cells[1:]) if len(cells) > 1 else ""
    prose = re.sub(r"`(invalid_declaration|different_estimand|implementation_gap|inference_gap|api_redirection)`", " ", prose)
    cnt = collections.Counter(i for x in sh(prose) for i in idx.get(x, ()))
    stated = set(r["stated"].split(";"))
    good = [(c, i) for i, c in cnt.items() if c >= 2]
    if not good: st, bc, h, wh, m = "none", "", 0, "", ""
    else:
        good.sort(reverse=True)
        h, i = good[0]; bc, wh = msgs[keys[i]]; m = keys[i][:200]
        codes = {msgs[keys[j]][0] for c, j in good if c >= max(2, h // 2)}
        st = "pass" if bc in stated else ("pass_alt" if codes & stated else "other")
    n[st] += 1
    w.writerow([r["line"], r["section"], r["stated"], bc, h, wh, st, m])
print(n)
