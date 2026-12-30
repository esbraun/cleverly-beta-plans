"""Condense complete readings for the report without adding shared-key costs."""

from pilot import out, pd, np

d = pd.read_csv(out / "readings.csv")
assert len(d) == 428 and not d.after.isin(["awaiting keys", "open"]).any()
print("screen", len(pd.read_csv(out / "audit-screen.csv")))
print(d.after.value_counts())
print(
    d.loc[
        d.after == "False",
        ["study", "group", "factor", "flags", "coverage_before", "coverage_after"],
    ]
)
print("refit readings", d.refitted.sum())
table = []
for slug, x in d.groupby("study"):
    y = x[x.refitted > 0]
    costs = x[x.after == "over budget"].hours
    table.append(
        dict(
            study=slug,
            stood=x.after.eq("rev 15 stands").sum(),
            green=x.after.eq("True").sum(),
            red=x.after.eq("False").sum(),
            other=x.after.isin(["new declaration", "incomplete ladder"]).sum(),
            groups=len(y),
            readings=int(y.refitted.sum()),
            low_factor=y.factor.min(),
            high_factor=y.factor.max(),
            over=len(costs),
            least=costs.min(),
            most=costs.max(),
            ledger=x.manifest.notna().any(),
        )
    )
pd.DataFrame(table).to_csv(out / "overview.csv", index=False, lineterminator="\n")
print(pd.DataFrame(table).round(5).to_string(index=False))
costs = pd.read_csv(out / "costs.csv")
costs["phase"] = costs.group.str.split("-").str[0]
rows = []
for slug, q in costs.groupby("study"):
    for shard in range(q.shards.iloc[0]):
        hours = (((q.draws - 1 - shard) // q.shards + 1) * q.seconds / 3600).sum()
        rows.append(dict(study=slug, shard=shard, hours=hours))
shards = pd.DataFrame(rows)
shards.to_csv(out / "shards.csv", index=False, lineterminator="\n")
print(shards.groupby("study").hours.agg(["sum", "min", "max", "mean"]))
print(costs.groupby(["study", "phase"]).hours.sum())
for path in out.glob("chance-*.csv"):
    p = pd.read_csv(path)
    print(path.name, len(p) - 1, p[p.probability < 1].to_string(index=False))
for path in out.iterdir():
    assert path.stat().st_size < 5000000, path
    if path.suffix in [".csv", ".py", ".md"]:
        raw = path.read_bytes()
        assert b"\r" not in raw and b":" + b"\\Users" not in raw and b":" + b"/Users" not in raw, (
            path
        )
