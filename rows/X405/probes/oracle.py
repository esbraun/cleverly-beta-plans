from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq
from tests.studies import learned_rule_fold_covariance_properties as f
from tests.studies.evidence.inference import clopper_pearson

here = Path(__file__).parent
flags = (
    pd.read_csv(here.parent / "learned-rule-withheld.csv")
    .set_index("position")
    .withheld
)
assert flags.index.is_unique and flags.isin([0, 1]).all()
df = []
start = 0
for spec in f.PROPERTY_DRAWS:
    piece = flags.loc[start : start + spec.replicates - 1].rename("held").reset_index()
    df.append(piece.assign(setting=spec.label, replicate=piece.position - start))
    start += spec.replicates
mask = pd.concat(df)
assert len(mask) == len(flags)
parts = []
for batch in pq.ParquetFile(
    f.STUDY.artifact("property-replicates.parquet")
).iter_batches(
    columns=["property", "cell", "replicate", "covered", "role"], use_threads=False
):
    x = batch.to_pandas()
    x["setting"] = x.cell.str.split("__").str[0]
    parts.append(x.merge(mask, on=["setting", "replicate"], validate="m:1"))
data = pd.concat(parts, ignore_index=True)
flags_by_tag = {}
for row in pd.read_csv(here / "attacks.csv").fillna("").itertuples():
    if row.held and row.setting != "small_constant_effect":
        flags_by_tag[row.setting, row.i] = row.held.split()
assert set(flags_by_tag) == set(
    map(tuple, mask.loc[mask.held == 1, ["setting", "replicate"]].values)
)
data["draw"] = data.held
for i in data.index[data.held == 1]:
    row = data.loc[i]
    tag = row.cell.split("__")[1]
    if row.property == "contrast_calls":
        tag = "call_" + tag
    data.loc[i, "held"] = int(tag in flags_by_tag[row.setting, row.replicate])
for column, filename in [("draw", "screen.csv"), ("held", "per-tag.csv")]:
    out = []
    for (family, cell), g in data.groupby(["property", "cell"]):
        n = len(g)
        assert g.replicate.nunique() == n
        shown = g[g[column] == 0]
        h = int(shown.covered.sum())
        s = len(shown)

        def low(k, m):
            return clopper_pearson(k, m, confidence_level=0.99).low

        out.append(
            [
                family,
                cell,
                n,
                n - s,
                int(g.covered.sum()),
                h,
                h / n,
                h / s,
                s / n,
                low(h, n),
                low(h, s),
                low(s, n),
            ]
        )
    table = pd.DataFrame(
        out,
        columns=[
            "family",
            "cell",
            "n",
            "held",
            "old",
            "hits",
            "all",
            "shown",
            "oracle",
            "all_lo",
            "shown_lo",
            "oracle_lo",
        ],
    )
    table.to_csv(here / filename, index=False, float_format="%.7f", lineterminator="\n")
    print(
        table[(table.held > 0) & (table.cell.str.contains("__value"))].to_string(
            index=False
        )
    )
