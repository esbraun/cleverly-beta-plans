"""Coverage of the shipped interval of thin-node-supplement on draws that the rule flags.
usage: coverage.py REPLAY_OUTPUT, from a cleverly-tmle checkout with the study's rows."""
import collections, glob, gzip, json, sys
import pandas as pd
from scipy.stats import beta
import tests.studies.canonical_thin_node_supplement as M
import tests.studies.thin_node_supplement_properties as P

rec = P.fit_records(pd.read_parquet(M.STUDY.artifacts / "property-replicates.parquet"))
flag = collections.defaultdict(dict)
for p in glob.glob(sys.argv[1] + "/thin-node-supplement-*.gz"):
    for line in gzip.open(p, "rt"):
        r = json.loads(line)
        if not r["primary"]:
            flag[r["key"][0]][r["key"][1]] = r["flag"]
print("cell visit shown | level flagged and no event in a path: draws, covered, lower 99%, share of shown")
for (c, h), g in rec[rec.arm == "rule"].groupby(["cell", "horizon"]):
    s = g[g.withheld == 0]
    a = s[(s.flagged == 1) & s.replicate.map(flag[c]).fillna(False).astype(bool)]
    if len(a):
        k = int(a.covered.sum())
        low = beta.ppf(.005, k, len(a) - k + 1) if k else 0
        print(c, h, len(s), "|", len(a), round(k / len(a), 3), round(low, 3), round(len(a) / len(s), 2))
