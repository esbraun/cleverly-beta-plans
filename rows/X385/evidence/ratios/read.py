from audit import report
from common import *
import tests.studies.canonical_thin_node_supplement as M
import tests.studies.thin_node_supplement_properties as P
import tests.studies.thin_node_supplement as D
from events import names
import ast
from tests.unit.test_policy_ratio_interval import (
    test_formula,
    test_reference_of_a_contrast,
)

for k in ["rr", "or"]:
    test_formula(k, False)
test_reference_of_a_contrast()
print("RR/OR hand calculation and moved contrast passed")


def load(file, n):
    a = pd.read_csv(root / (file + ".csv"), header=None)
    assert list(a[0]) == list(range(n))
    return a


for c, g in load("pilot", 80).groupby(1):
    print(c, g.groupby([2, 3, 4]).size())
    report("returned", g.loc[g[3].isin(["zero", "paid"]), 5])
    report("no hit", g.loc[g[2] == 0, 5])
    print("unpaid factors", g.loc[g[3] == "unpaid", 8].agg(["min", "max"]))
for c, h in [("swapped", 2), ("unequal", 3)]:
    f = load("pilot-" + c, 100)
    t = (h - 1) * 9
    print(c, f[t + 1].value_counts())
    for b in [True, False]:
        g = f[((f[t + 2] > 0) == b) & (f[t + 6] == 1)]
        report(str(b), g[t + 7])
        report("with path", g[g[t + 5] > 0][t + 7])
        report("without path", g[g[t + 5] == 0][t + 7])
        report("first visit flat", g[g[2] > 0][t + 7])
        report("first visit varying", g[g[2] == 0][t + 7])
for n in [2400, 18000]:
    print(load("late-" + str(n), 2)[3].tolist())
    f = load("stress-" + str(n), 12)
    for b, g in f.groupby([1, 4]):
        report((n, b), g[6])
rows = P.fit_records(pd.read_parquet(M.STUDY.artifacts / "property-replicates.parquet"))
saved = {
    line.split()[0]: dict(ast.literal_eval(line.split(" ", 1)[1]))
    for line in (root / "repro-b.txt").read_text().splitlines()
}
for c in names:
    h = D.CELLS[c].horizon
    a = rows[rows.cell == c]
    rule = a[(a.arm == "rule") & (a.horizon == h)]
    for flag in (0, 1):
        yes = saved[c].get((c, h, flag, True), 0)
        no = saved[c].get((c, h, flag, False), 0)
        assert not (yes and no)
        assert sum((rule.replicate < 2) & (rule.flagged == flag)) == yes + no
    print(c, "missing", D.CELLS[c].replicates - a.replicate.nunique())
    report("committed flagged", rule.loc[rule.flagged == 1, "covered"])
    assert D.gate_table(a).verdict.eq("pass").all()
