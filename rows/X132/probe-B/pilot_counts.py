"""Assemble each gated cell's pilot count (k, n, source) from P0-B and the probes."""
import json, sys
sys.path.insert(0, ".")
import pandas as pd
from tests.studies import inverse_weight_calibration_longitudinal as S
D = sys.argv[1]
out = {}
r = pd.read_parquet("p0b/p0b-records.parquet")
def payloads(g): return [json.loads(x) for x in r[r.group == g].payload]
def oracle_from_members(prefix, group, recs, src):
    # recs: list of dicts with "any" (bool) and "p" {member: p or None}
    out[f"{prefix}__any"] = (sum(bool(x["any"]) for x in recs), len(recs), src)
    for m in S.members_of(S.GROUPS[group]):
        ps = [x["p"].get(m) for x in recs]
        k = sum(p is None or p < 0.05 for p in ps)
        out[f"{prefix}__{S.slug(m)}"] = (k, len(ps), src)
for prefix, group, pg in (("S-LB0", "O-LB0", "orc-LB0"), ("S-LB3", "O-LB3", "orc-LB3"), ("S-LB6", "O-LB6", "orc-LB6")):
    full = [p for p in payloads(pg) if p.get("full")]
    recs = [{"any": p["any"], "p": {k: v["p"] for k, v in p["members"].items()}} for p in full]
    oracle_from_members(prefix, group, recs, f"P0-B {pg}")
for cell, pg, label in (("T-LB0__always", "orc-LB0", "cumulative (always)"), ("T-LB0__never", "orc-LB0", "cumulative (never)"),
                        ("T-LB3__always", "orc-LB3", "cumulative (always)"), ("T-LB3__never", "orc-LB3", "cumulative (never)")):
    vals = [p["learned"].get(label) for p in payloads(pg)]
    out[cell] = (sum(v is None or v["p"] is None or v["p"] < 0.05 / 23 for v in vals), len(vals), f"P0-B {pg} gate (ii)")
glm = payloads("fit-LB0-glm")
out["F-LB0__any"] = (sum(p["any_member"] for p in glm), len(glm), "P0-B fit-LB0-glm")
def fit_cum(pg):
    ps = payloads(pg)
    return sum(any(m["finding"] for k, m in p["members"].items() if k.startswith("cumulative")) for p in ps), len(ps)
def fit_tr(pg):
    ps = payloads(pg)
    return sum(any(m["finding"] for k, m in p["members"].items() if k.startswith("treatment[")) for p in ps), len(ps)
out["D-LB1__per_node"] = (*fit_tr("fit-LB1--2-2000"), "P0-B fit-LB1--2-2000")
out["D-LB1-4000__cumulative"] = (*fit_cum("fit-LB1--2-4000"), "P0-B fit-LB1--2-4000")
out["D-LB4__cumulative"] = (*fit_cum("fit-LB4--2-2000"), "P0-B fit-LB4--2-2000")
out["D-LB5__cumulative"] = (*fit_cum("fit-LB5"), "P0-B fit-LB5")
bal = {g: payloads(g) for g in ("bal-LB0", "bal-LB3")}
out["B-LB0"] = (sum(p["any"] for p in bal["bal-LB0"]), len(bal["bal-LB0"]), "P0-B bal-LB0")
out["B-LB3"] = (sum(p["any"] for p in bal["bal-LB3"]), len(bal["bal-LB3"]), "P0-B bal-LB3")
p2 = json.load(open(f"{D}/probe2/p.json"))
seams = p2["seams"]
out["M-swap"] = (sum("treatment[2] arm 1 (always)" in x["swap"] for x in seams), len(seams), "probe 2 seams")
out["M-post"] = (sum(any(n.startswith("cumulative") for n in x["post"]) for x in seams), len(seams), "probe 2 seams")
b1 = p2["band_LB1"]
out["B-LB1"] = (sum(any(rw[0] == "confounding" for rw in x["rows"]) for x in b1), len(b1), "probe 2 band_LB1")
p4 = json.load(open(f"{D}/probe4/p.json"))
def from_records(group, xs):
    return [{"any": x.get("any", 1.0) == 1.0, "p": {m: (0.0 if x.get(f"p05__{S.slug(m)}", 1.0) == 1.0 else 1.0) for m in S.members_of(S.GROUPS[group])}} for x in xs]
try:
    p6 = json.load(open(f"{D}/probe6/p.json"))
except FileNotFoundError:
    p6 = {}
oracle_from_members("S-IPSI", "O-IPSI", p4["ipsi_oracle"] + from_records("O-IPSI", p6.get("O-IPSI", [])), "probes 4 and 6 O-IPSI")
if len(p4.get("oracle_LB5", [])) >= 1000:
    oracle_from_members("S-LB5", "O-LB5", p4["oracle_LB5"], "probe 4 oracle_LB5")
p7 = json.load(open(f"{D}/probe7/p.json"))
try:
    for k, v in json.load(open(f"{D}/probe7/p2.json")).items():
        p7[k] = p7.get(k, []) + v
except FileNotFoundError:
    pass
v = p7["F-LB5c"]; out["F-LB5c__any"] = (sum(x.get("any", 1.0) == 1.0 for x in v), len(v), "probe 7 F-LB5c (competing learner in L_t, A_t)")
oracle_from_members("S-LB5c", "O-LB5c", from_records("O-LB5c", p7.get("O-LB5c", [])), "probe 7 O-LB5c")
v = p7.get("B-F-LB0", []); out["B-F-LB0"] = (sum(x.get("any", 1.0) == 1.0 for x in v), len(v), "probe 7 B-F-LB0")
v = p4["ipsi_glm_LB1_4000"]; dipsi = [sum(x["any"] for x in v), len(v)]
v = p2["ipsi_glm_LB0"]; fipsi = [sum(x["any"] for x in v), len(v)]
try:
    p5 = json.load(open(f"{D}/probe5/p.json"))
except FileNotFoundError:
    p5 = {}
if "O-LBC" in p5:
    pass
oracle_from_members("S-LBC", "O-LBC", from_records("O-LBC", p7["O-LBC"]), "probe 7 O-LBC (cluster intercept in the treatment law)")
if "F-IPSI" in p5:
    fipsi[0] += sum(x.get("any", 1.0) == 1.0 for x in p5["F-IPSI"]); fipsi[1] += len(p5["F-IPSI"])
if "D-IPSI" in p5:
    dipsi[0] += sum(x.get("any") == 1.0 for x in p5["D-IPSI"]); dipsi[1] += len(p5["D-IPSI"])
out["F-IPSI__any"] = (*fipsi, "probes 2 and 5 F-IPSI")
out["D-IPSI__any"] = (*dipsi, "probes 4 and 5 D-IPSI (n = 4000)")
missing = [c for c, cell in S.CELLS.items() if cell.gated and c not in out]
print("missing", missing)
json.dump(out, open(f"{D}/pilot.json", "w"), indent=0)
