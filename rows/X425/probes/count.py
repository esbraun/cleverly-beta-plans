"""Count exposure from the lean summaries and print paired losses."""
import csv
from pathlib import Path

root = Path("tmle/tests/canonical")
a = root/"policy_ratio_interval"
b = root/"missingness_tilt_inference"
for path, col, prefix in [(a/"verdicts.csv","read",("par_","paf_")),
                          (b/"summary.csv","estimand",("par[","paf["))]:
    rows = [x for x in csv.DictReader(path.open()) if x[col].startswith(prefix)]
    print(path.parent.name,len(rows),sum(int(x.get("replicates",4000)) for x in rows))
    for x in rows:
        print(x.get("cell",x.get("scenario")),x[col],x["coverage"])
for path in [a/"rows.parquet",b/"replicates.parquet",b/"property-replicates.parquet"]:
    print(path.name,path.exists())
for path in sorted(Path().glob("*.csv")):
    for x in csv.DictReader(path.open()):
        if x["rhit"]=="True" and x["finitehit"]=="False":
            print(path.stem,x["key"],x["i"],x["m"],x["ev"],x["truth"],x["psi"],
                  [(round(float(x[k+"lo"]),6),round(float(x[k+"lo"])+float(x[k]),6))
                   for k in ["r","finite","cap"]])
