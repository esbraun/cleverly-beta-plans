"""Read the gates of learned-regimen-fold-covariance with the draws that the rule hides. usage: read.py FLAGS..."""
import collections, json, sys, warnings
import pandas as pd
from tests.studies import learned_regimen_fold_covariance as study
warnings.filterwarnings("ignore")
S = collections.defaultdict(dict)
for f in sys.argv[1:]:
    for l in open(f):
        c, i, s = json.loads(l); S[c][i] = s
P = pd.read_parquet("tests/canonical/learned_regimen_fold_covariance/property-replicates.parquet")
fmt = lambda q: "{:.4f}-{:.4f}".format(*q)
for c in sorted(S):
    g = P[P.cell == c].rename(columns={"std_error": "se"}).set_index("replicate").sort_index()
    st = pd.Series(S[c]); new = st.index[st == "constant_node_plugin"]
    flag = new[g.loc[new, "shown"].to_numpy(bool)]
    other = {k: int(v) for k, v in st[~st.isin(["influence_curve", "constant_node_plugin"])].value_counts().items()}
    done = len(st) == len(g)
    before = study.summarize(c, g)
    left = g.copy(); left.loc[flag, "shown"] = False
    after = study.summarize(c, left)
    miss = g.copy(); miss.loc[flag, "covered"] = 0
    asmiss = study.summarize(c, miss)
    print(json.dumps(dict(cell=c, fitted=len(st), of=len(g), flagged=len(new), lost=len(flag), lost_covered=int(g.loc[flag, "covered"].sum()), other=other,
        red_before=before["red"], red_after=after["red"], red_as_misses=asmiss["red"], coverage=[fmt(x["coverage_interval"]) for x in (before, after, asmiss)], ratio=[fmt(x["ratio_interval"]) for x in (before, after)], missing=round(1 - left.shown.mean(), 4), complete=done)))
