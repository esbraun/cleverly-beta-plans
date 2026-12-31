"""Run from the workspace root. Resample saved row indices only."""

from pathlib import Path
import json, re, hashlib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.stats import beta, t

D = Path("tmle/tests/canonical/mediation_incremental")
B = Path("base") / D.relative_to("tmle")
E = Path(__file__).parent


def csv(f, root=D):
    return pd.read_csv(root / (f + ".csv"), float_precision="round_trip")


def digest(f):
    with open(f, "rb") as h:
        return hashlib.file_digest(h, "sha256").hexdigest()


m = json.loads((D / "manifest.json").read_bytes())
b = json.loads((B / "manifest.json").read_bytes())
print(
    "config differences",
    [
        k
        for k in m["configuration"]
        if m["configuration"][k] != b["configuration"].get(k)
    ],
)
for k, v in m["sha256"].items():
    assert digest(D / k) == v, k
for k, v in m["study_module_sha256"].items():
    assert digest(Path("tmle") / k) == v, k
for k, v in re.findall(r"sha256 (.*?): (\w+)", (D / "run.log").read_text()):
    assert digest(D / k) == v, k
assert (
    m["sha256"]["replicates.parquet"]
    in Path("tmle/tests/studies/evidence/red_cells.py").read_text()
)
print("hashes OK", len(m["sha256"]), len(m["study_module_sha256"]))

cols = ["property", "cell"]
t1 = csv("properties").set_index(cols)
t0 = csv("properties", B).set_index(cols)
assert t1.index.is_unique and t1.index.equals(t0.index)
for k in ["n", "role", "replicates", "failed_replicates", "truth"]:
    assert t1[k].equals(t0[k]), k
print("changed", t1[t1.passed != t0.passed].index.tolist())
lost = {}
for f in csv("property-failures").itertuples():
    for label in f.scenarios.split(";"):
        assert label not in lost
        lost[label] = f.replicates

# Additional comparisons, keeping only the affected rows.
sel = t1.loc["interval_calibration"]
for sub in [
    sel.loc[sel.role == "positive"].filter(regex="^S_(de|ie)", axis=0),
    sel[(sel.role == "positive") & ~sel.index.str.match("S_(de|ie)")],
    t1.loc["calibration_reading"],
]:
    print(sub[["se_ratio", "coverage"]].agg(["min", "max"]))
print(
    t0.loc["interval_calibration"]
    .query("role=='positive'")
    .filter(regex="^S_(de|ie)", axis=0)[["coverage", "se_ratio"]]
)
for key in [
    ("interval_calibration", "S_ie_x2__correctly_specified"),
    ("power", "S_ie_x2__alternative"),
]:
    for root in [B, D]:
        frame = pd.read_parquet(
            root / "property-replicates.parquet",
            filters=[("property", "==", key[0]), ("cell", "==", key[1])],
            columns=[
                "replicate",
                "estimate",
                "truth",
                "covered",
                "rejected",
                "std_error",
            ],
        )
        low = frame.estimate < frame.truth
        print(
            key,
            root.parts[0],
            len(frame),
            frame.covered.sum(),
            frame.rejected.sum(),
            "below/above",
            ((frame.covered == 0) & low).sum(),
            ((frame.covered == 0) & ~low).sum(),
            "normal rejections",
            (frame.estimate.abs() > 1.95996398454 * frame.std_error).sum(),
        )
        if root == B:
            before = frame
        else:
            assert frame.estimate.equals(before.estimate)
            assert frame.replicate.equals(before.replicate)
            flips = (before.rejected == 1) & (frame.rejected == 0)
            print(
                "dropped above truth, far misses",
                ((~low) & flips).sum(),
                ((~low) & flips & (before.covered == 0)).sum(),
            )
            print(pd.crosstab(before.rejected, frame.rejected))
g = t1.loc["targeting_necessity"]
pair = []
for c in g.index[g.role == "positive"]:
    a = g.loc[c]
    z = g.loc[c.replace("targeted", "untargeted")]
    pair.append(abs(z.mean_estimate - a.mean_estimate) / a.empirical_se)
print("min displacement", min(pair), g.targeting_displacement.unique())
print(
    "excluded zero",
    g[(g.role == "positive") & (g.bias_ci_lower * g.bias_ci_upper > 0)].index,
)
print("failure cases")
print(csv("property-failures").group_id.to_list())

refits = E.parents[1] / "evidence-review/refits"
pred = csv("incremental-properties", refits).set_index(cols)
cells = csv("incremental-cells", refits).set_index(cols)
print("projected rows", cells.n.sum(), "withheld", cells.withheld.sum())
for k in ["coverage", "se_ratio", "rejection_rate", "passed"]:
    gap = ~np.isclose(
        pred.loc[cells.index, k].astype(float),
        t1.loc[cells.index, k].astype(float),
        atol=1e-11,
        rtol=1e-10,
    )
    print(k, "differences vs projection", gap.sum())
print(t1.loc["power"][["rejection_rate", "rejection_ci_lower", "rejection_ci_upper"]])
print(t0.loc["power"][["rejection_rate", "rejection_ci_lower", "rejection_ci_upper"]])
print("calibration efficient spread")
print(
    sel.loc[sel.role == "positive"].filter(regex="^S_(de|ie)", axis=0)[
        ["efficiency_empirical_ratio", "efficiency_reported_ratio"]
    ]
)
print("ledger")
doc = Path("tmle/docs/technical-reference/method-evidence/red-cells.md").read_text(
    encoding="utf8"
)
rows = [
    line
    for line in doc.splitlines()
    if line.startswith("| [")
    and line.split("|")[2].strip() in ("truth", "property", "paired", "accounting")
]
print(len(rows), len(set(line.split("|")[1] for line in rows)))
