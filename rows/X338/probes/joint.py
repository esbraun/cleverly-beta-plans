"""Retabulate stored draws only. Run from the row or workspace."""
import json
from pathlib import Path
from statistics import mean
from collections import Counter
base = Path(__file__).parent
out = ["# Selection with the joint trigger only", "",
       "Each term with at least one low ratio. Entries give hits/draws, with the small bound on the same draws where recorded. B uses its empirical centre. These are potential intervals before other status checks. Pooling describes these files only. Terms within fits share draws.", "",
       "|Law|Term|Shown|Reference|Low ratio shown|Reference|Withheld|Reference|",
       "|---|---|---|---|---|---|---|---|"]
tot = Counter()
def score(rows, key, ref=False):
    if ref:
        rows = [v for v in rows if v["ref"]]
        key += " ref"
    hits = sum(l <= truth <= u for l,u in
               (v["ref"] if ref else (v["lo"],v["hi"]) for v in rows))
    tot[key] += hits
    tot[key+" n"] += len(rows)
    return f"{hits}/{len(rows)}" if rows else "—"
for file in sorted(base.glob("*.jsonl")):
    a = [json.loads(line) for line in file.open()]
    for term in a[0]["data"]:
        vals = [r["data"][term] for r in a]
        if min(v["R"] for v in vals) >= .95:
            continue
        truth = vals[0]["t"]
        if truth is None:
            truth = mean(v["psi"] for v in vals)
        for v in vals:
            assert v["hold"] == (v["R"] < .95 and v["H"] >= .65)
        shown = [v for v in vals if not v["hold"]]
        low = [v for v in shown if v["R"] < .95]
        withheld = [v for v in vals if v["hold"]]
        row = [file.stem,term]
        for key,group in [("shown",shown),("low",low),("held",withheld)]:
            row.extend([score(group,key),score(group,key,True)])
            score([v for v in group if v["ref"]],key+" paired")
        out.append("|"+"|".join(row)+"|")
        if (file.stem,term)==("E1","dose"):
            print(row,vals[26])
for k in ("shown","low","held"):
    out.append("")
    out.append(f"**{k.capitalize()}** " + ", ".join(f"{label} {tot[j]}/{tot[j+' n']}" for label,j in zip(("overall","paired","reference"),(k,k+" paired",k+" ref"))))
v = [v for line in (base/"public.ndjson").open() for v in json.loads(line)["terms"].values() if v["shown"]]
out.extend(["",f"Ordinary public intervals {len(v)}, low {sum(i['R']<.95 for i in v)}, joint {sum(i['R']<.95 and i['H']>=.65 for i in v)}, T2 {sum(i['T2'] for i in v)}."])
print(*out[-8:],sep="\n")
(base/"joint.md").write_text("\n".join(out)+"\n",encoding="utf8",newline="\n")
