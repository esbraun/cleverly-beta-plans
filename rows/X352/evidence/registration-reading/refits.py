from pathlib import Path
from hashlib import sha256
import pandas as pd
from scipy.stats import binomtest

base = Path("tmle/tests/canonical")
source = Path("plans/rows/X352/evidence-review/refits")
ledger = (base / "recorded-before.md").read_text()
for s, name in dict(
    strata="tmle3_stratified",
    mar="tmle_mar_attributable",
    ext="ctmle_oat_per_arm_parametric_extensions",
    static="mediation_static",
    tilt="missingness_tilt_inference",
).items():
    folder = base / name
    digest = sha256((folder / "manifest.json").read_bytes()).hexdigest()
    assert f"| `{name}` | `{digest}`" in ledger
    a = pd.read_csv(source / f"{s}-cells.csv", float_precision="round_trip")
    print(s, len(a), a.n.sum(), int((a.covered_now < a.covered_before).sum()))
    if s == "tilt":
        for r in a.itertuples():
            h = round(r.n * r.covered_now)
            print(
                r.estimand,
                h,
                round(r.withheld * r.n),
                binomtest(h, r.n).proportion_ci(0.99).low,
            )
        continue
    index = ["property", "cell"]
    x = pd.read_csv(
        folder / "properties.csv", index_col=index, float_precision="round_trip"
    ).sort_index()
    y = pd.read_csv(
        source / f"{s}-properties.csv", index_col=index, float_precision="round_trip"
    ).sort_index()
    assert x.index.equals(y.index)
    cols = [k for k in x if "pass" in k or "verdict" in k or x[k].dtype == bool]
    pd.testing.assert_frame_equal(x[cols], y[cols])
    print(len(x), cols)
    delta = (x.mean_estimate - y.mean_estimate).abs().dropna()
    print("largest mean change", delta.idxmax(), delta.max())
    print(
        delta[delta.index.get_level_values(1).str.contains("par|paf|iie")].nlargest(3)
    )
    print(
        a.loc[
            (a.covered_now < a.covered_before) & a.cell.str.contains("par|paf|iie|band")
        ]
        .head(4)
        .to_string(index=False)
    )
print("all five hashes and four property verdict sets match")
