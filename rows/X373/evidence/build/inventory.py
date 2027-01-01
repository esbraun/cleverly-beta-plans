import csv,hashlib
from pathlib import Path
rows=list(csv.reader((Path(__file__).parents[2]/"probes/inventory.tsv").open(),delimiter="\t"))[1:]
counts=[sum(int(r[i]) for r in rows) for i in range(2,6)]
for name in ("correlated_contrast_interval","msm_cumulative_bound"):
    for i,table in enumerate(("summary","properties","equivalence","performance-tests")):
        with Path("tmle/tests/canonical",name,table+".csv").open() as f:
            counts[i]+=max(0,len(list(csv.reader(f)))-1)
print(len(rows)+2,counts)
print(hashlib.sha256(Path("tmle/tests/canonical/deep_ltmle_stack/manifest.json").read_bytes()).hexdigest())
