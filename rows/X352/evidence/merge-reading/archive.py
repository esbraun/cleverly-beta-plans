"""Check the recorded keys and the coverage denominators without simulating."""
from pathlib import Path
import csv
import cleverly
import numpy as np
import pyarrow.parquet as pq
from scipy.stats import binomtest
from tests.studies import policy_ratio_interval as study

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
print("verified", Path.cwd().name)
folder = Path("tests/canonical/policy_ratio_interval")
with (folder / "verdicts.csv").open(encoding="utf8", newline="") as f:
    scores = {(r["cell"], r["read"]): r for r in csv.DictReader(f)}
fields = ["cell", "read", "index", "smoke", "covered", "lost", "withheld"]
df = pq.read_table(folder / "rows.parquet", columns=fields, use_threads=False).to_pandas()
assert not df.smoke.any() and len(df) == 200000
assert len(df[["cell", "index"]].drop_duplicates()) == 108000
assert set(scores) == {(cell, read) for cell, reads in study.READS.items() for read in reads}
for pair, group in df.groupby(["cell", "read"], observed=True):
    assert np.array_equal(np.sort(group["index"]), np.arange(4000))
    g = group if pair[0] != "tilt_few" else group[(group.lost == 1) | (group.withheld == 0)]
    n = len(g)
    k = int(((g.lost == 0) & (g.withheld == 0) & (g.covered == 1)).sum())
    score = scores[pair]
    assert n == int(score["eligible"])
    ci = binomtest(k, n).proportion_ci(.99, method="exact")
    np.testing.assert_allclose([k/n, ci.low, ci.high],
                               [float(score[x]) for x in ("coverage", "lower", "upper")],
                               atol=1e-10, rtol=1e-10)
    if pair[0] == "tilt_few":
        print(pair, k, "of", n)
print("108000 sample keys, 200000 reads, all 50 coverage fractions and exact 99% limits OK")
