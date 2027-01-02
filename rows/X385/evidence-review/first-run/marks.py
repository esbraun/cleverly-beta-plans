"""Write tests/diagnostics/x385_constant_level/samples.csv from the saved replays."""
import collections, csv, glob, gzip, json, sqlite3
R = []; P = "/tmp/w/pl/rows/X385/evidence-review/"
def add(study, setting, reading, samples, ids, note=""):
    ids = sorted(ids); listed = " ".join(map(str, ids)) if len(ids) <= 1000 else ""
    R.append([study, setting, reading, samples, len(ids), listed, note])
def name(d):
    k = d["key"]
    if isinstance(k[0], list): k = k[0]
    if d["study"] == "learned-regimen-fold-covariance" and d["primary"]: return "primary"
    return "/".join(dict.fromkeys(str(x) for x in k if isinstance(x, str) and x != d["study"])) if isinstance(k, list) else str(k)
for f in sorted(glob.glob("/tmp/w/rep/fr/s_*.jsonl")):
    N = collections.Counter(); M = collections.defaultdict(set)
    for l in open(f):
        d = json.loads(l); k = name(d)
        if "fold-covariance" in d["study"] and d["primary"] is False and d["key"][0] == "primary": continue
        N[k] += 1
        if d["flag"]: M[k].add(d["key"][0][[i for i, x in enumerate(d["key"][0]) if isinstance(x, int)][0]] if isinstance(d["key"][0], list) else d["key"][1])
    for k in N: add(d["study"], k, "screen", N[k], M[k])
db = sqlite3.connect("/tmp/w/rep/ext1.sqlite"); E = collections.defaultdict(lambda: [0, set(), 10**9, 0])
for s, i, d in db.execute("select stream,i,data from flags"):
    k = E[s]; k[0] += 1; k[2] = min(k[2], i); k[3] = max(k[3], i)
    if json.loads(d)["flag"]: k[1].add(i)
for s, (n, ids, a, b) in E.items():
    t = json.loads(s); add(t[0], "/".join(t[2:]), "extended screen", n, ids, f"samples {a} to {b}")
W = "refit of the marked samples"
for c, v in json.load(open("/tmp/w/rep/fr/strata_cells.json")).items():
    if c.endswith("declared"): add("learned-rule-strata", c, W, 14800, v, "intervals withheld")
F = json.load(open(P + "third-run/fold_cells.json"))["readings"]
G = {}
for l in open(P + "third-run/fold-gates.out"):
    w = l.split()
    if len(w) > 5 and w[0] != "contrast_calls": G[w[1]] = int(w[3])
for c, v in F.items():
    if c in G: add("learned-rule-fold-covariance", c, W, G[c], v["new"], "intervals withheld")
sh = [json.loads(l) for f in glob.glob("SHARED/x385-replay2-backup/few-cluster-*.jsonl.gz") for l in gzip.open(f, "rt")]
for s in sorted({d["study"] for d in sh}):
    x = [d for d in sh if d["study"] == s]; add(s, x[0]["key"][0], "all samples", len(x), [d["key"][1] for d in x if d["flag"]])
few = json.load(open(P + "first-run/few.json"))
for c, n in (("rows_ltmle", 60000), ("packed_ltmle", 200000)):
    bad = {x[1] for x in few if x[0] == c and any(s == "constant_node_plugin" for s in x[3])}
    add("projection-thin-cells", c, "refit of every sample with at most two thin rows", n, bad, "intervals withheld")
new = collections.defaultdict(set)
for l in open("/tmp/w/rep/fr/s_projection-thin-cells.jsonl"):
    d = json.loads(l)
    if d["flag"] and any(a["estimate"] != b["estimate"] for a, b in zip(d["on"]["rows"], d["off"]["rows"])): new[d["key"][0]].add(d["key"][1])
for c, v in new.items(): add("projection-thin-cells", c, W, 400, v, "samples drawn again")
add("learned-rule-optimal-regret", "small and weak effects, all", "screen", 400, [], "see note") if 0 else None
O = collections.defaultdict(lambda: [set(), set()])
for l in open(P + "third-run/optimal-regret-off.out"):
    w = l.split()
    if w: O[w[1]][0].add(int(w[0])); "hidden" in l and O[w[1]][1].add(int(w[0]))
for c, (a, b) in O.items(): add("learned-rule-optimal-regret", c, "screen", 400, a, f"already withheld before the check: {' '.join(map(str, sorted(b)))}" if b else "")
S = collections.defaultdict(dict)
for f in ("/tmp/w/rep/fc/a.jsonl", "/tmp/w/rep/fc/e.jsonl", "SHARED/x385/fold-cov/c.jsonl"):
    for l in open(f):
        try: c, i, s = json.loads(l)
        except ValueError: continue
        S[c][i] = s
full = dict(N2=2000, U1=8000, U2=8000, U3=8000, U6=20000, U8=8000, O1=8000, O2=12000, O3=11000)
for c, n in full.items():
    if len(S[c]) == n: add("learned-regimen-fold-covariance", c, "all samples", n, [i for i, s in S[c].items() if s == "constant_node_plugin"])
    else: print("incomplete", c, len(S[c]), n)
R.sort(key=lambda r: (r[0], r[1], r[2]))
with open("/tmp/w/bld/tests/diagnostics/x385_constant_level/samples.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["study", "setting", "reading", "samples", "marked", "marked_samples", "note"]); w.writerows(R)
for r in R:
    if r[4]: print(r[0], r[1], r[2], r[3], r[4], r[6][:50])
