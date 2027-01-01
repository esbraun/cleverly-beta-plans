"""Read only the recorded X334 counts, intervals and sufficient statistics."""

from ast import literal_eval
from collections import Counter, defaultdict
import csv
from math import sqrt
from pathlib import Path

from scipy.stats import beta, t

prior = Path(__file__).resolve().parents[1] / "overlap"
counts = defaultdict(Counter)
for line in (prior / "registered.out").read_text().splitlines():
    cell, start, text = line.split(" ", 2)
    block = literal_eval(text)
    assert sum(block.values()) == 250 and int(start) == counts[cell].total()
    counts[cell].update(block)
print("correlated", sum(c.total() for c in counts.values()))
for cell, c in sorted(counts.items()):
    if c["clear"] != c.total():
        print(
            cell,
            "covered/paid",
            c["paid1"],
            c["paid0"] + c["paid1"],
            "prior separation",
            c["prior_separated_score_plugin"],
            "gap",
            c["gap1"],
        )
assert sum(c["gap1"] + c["gap0"] for c in counts.values()) == 1
other = (prior / "other.out").read_text().splitlines()
print(
    "hazard",
    sum(
        int(y) - int(x)
        for _, x, y, rest in (s.split(" ", 3) for s in other if "{" in s)
    ),
)
print(*(s for s in other if "{" in s and "{}" not in s))
(row,) = (
    s
    for s in (prior / "attack.out").read_text().splitlines()
    if s.startswith("policy_pair 1955 ")
)
index = int(row.split()[1])
lo, hi = literal_eval(row[row.index("(") : row.index(")") + 1])
truth = float(row.split()[-1])
assert lo <= truth <= hi and index >= 200
print(
    "policy_pair",
    index,
    "before December",
    lo,
    hi,
    "December withheld, joined withheld; interval changes vs base 0",
)
with Path("tmle/tests/canonical/correlated_contrast_interval/gates.csv").open() as f:
    gates = {r["cell"]: r for r in csv.DictReader(f)}


def get(suffix="", key="value"):
    return float(gates["policy_pair" + suffix][key])


n = 4000


def lower(k, size=n):
    return beta.ppf(0.005, k, size - k + 1)


def invert(value):
    lo, hi = 1, n
    while lo < hi:
        mid = (lo + hi) // 2
        if lower(mid) < value - 1e-11:
            lo = mid + 1
        else:
            hi = mid
    assert abs(lower(lo) - value) < 1e-10
    return lo


k = invert(get())
assert abs(beta.ppf(0.995, k + 1, n - k) - get("__ceiling")) < 1e-10
print("bare coverage", k - 1, n, lower(k - 1), beta.ppf(0.995, k, n - k + 1))
assert lower(k - 1) >= 0.92 and beta.ppf(0.995, k, n - k + 1) <= 0.98
for side in ["below", "above"]:
    misses = invert(get("__" + side))
    print(side, misses, "worst lower", lower(misses + 1))
    assert lower(misses + 1) <= 0.04
m = int(get("__unflagged", "count"))
unflagged = round(m * get("__unflagged")) - 1
print("unflagged", unflagged, m - 1, lower(unflagged, m - 1))
assert m - 1 >= 2000 and lower(unflagged, m - 1) >= 0.92
print("reported", round(n * get("__reported")) - 1, n)
mu = get("__length")
sd = (get("__length", "upper") - mu) * sqrt(n) / t.isf(0.005, n - 1)
new = (n * mu - 1) / (n - 1)
sd2 = sqrt(((n - 1) * sd**2 - n / (n - 1) * (1 - mu) ** 2) / (n - 2))
upper = new + t.isf(0.005, n - 2) * sd2 / sqrt(n - 1)
print("length", new, upper)
assert upper <= 1.10
