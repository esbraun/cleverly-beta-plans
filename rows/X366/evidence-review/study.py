from pathlib import Path
import csv,re,collections
p=Path("tmle/tests/canonical")
total=0
for f in p.rglob("*.csv"):
    with f.open(encoding="utf-8-sig") as h:
        rows=csv.DictReader(h)
        cols=rows.fieldnames or []
        folds=[c for c in cols if re.fullmatch(r"(?:selection_|validation_|outer_)?fold(?:_id|_label)?",c,re.I)]
        if not folds: continue
        print(f.relative_to(p),cols[:16])
        if "w" in cols and "A" in cols:
            cells=collections.defaultdict(list)
            for row in rows: cells[row[folds[0]]].append(row)
            for k,g in sorted(cells.items()):
                print(k,len(g),round(sum(float(j["w"]) for j in g),3),
                      [len({j[c] for j in g if float(j["w"])>0}) for c in ("A","A3")])
        total+=1
print(total)
