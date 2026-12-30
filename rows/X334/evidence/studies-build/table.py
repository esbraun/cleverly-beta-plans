"""Assemble readings by key, never substituting a screen factor for a full refit."""

from pilot import pd, out, np

m = pd.read_csv(out.parent / "registered-margins.csv")
g = pd.read_csv(out.parent / "se-length-refits.csv")
r = pd.concat(pd.read_csv(path) for path in out.glob("read-*.csv"))
c = pd.concat(pd.read_csv(path) for path in out.glob("cost-*.csv"))
keys = ["study", "group"]
d = (
    m[keys + ["mean"]]
    .rename(columns={"mean": "rev15_probe_only"})
    .merge(c[keys + ["multiple", "hours", "label"]], how="left", validate="1:1")
    .merge(r, on=keys, how="left", validate="1:1")
    .merge(
        g[keys + ["gate"]].rename(columns={"gate": "registered_gate"}), how="left", validate="1:1"
    )
)
d.gate = d.gate.fillna(d.registered_gate)
d.loc[d.group.str.startswith("root_n_rate/"), "gate"] = "derived SE slope"
assert d.gate.notna().all()
for i, x in d[d.after.isna()].iterrows():
    if x.study in {"hazard-time-varying-multinode", "mtp-policy-variance"}:
        d.loc[i, ["before", "after"]] = ["invalidated study", "new declaration"]
    elif x.group.endswith(" (other cell)"):
        d.loc[i, "gate"] = "derived SE slope"
        parts = d[(d.study == x.study) & d.group.str.startswith("root_n_and_efficiency/")]
        if parts.empty or parts.multiple.isna().all():
            d.loc[i, "after"] = "rev 15 stands"
        elif (out / ("slope-" + x.study + ".csv")).exists():
            ladder = pd.read_csv(out / ("slope-" + x.study + ".csv"))
            assert (ladder.slope + " (other cell)").eq(x.group).all()
            controls = ladder[ladder.role == "control"]
            d.loc[i, ["before", "after"]] = [str(ladder.before.iloc[0]), str(ladder.after.iloc[0])]
            d.loc[i, "reason"] = (
                "Refit count here is the additional control rung only. See slope table for each rung."
            )
            d.loc[i, "refitted"] = controls.refitted.sum()
            d.loc[i, "factor"] = np.average(controls.factor, weights=controls.refitted)
            d.loc[i, "core_hours"] = controls.hours.sum()
        else:
            d.loc[i, "before"] = "True"
            d.loc[i, "after"] = "incomplete ladder"
            d.loc[i, "reason"] = (
                "Slope needs the entire ladder including the smallest control rung."
            )
    elif pd.isna(x.multiple):
        d.loc[i, "after"] = "rev 15 stands"
    else:
        d.loc[i, "after"] = "awaiting keys"
d.loc[d.after.eq("rev 15 stands"), "before"] = "rev 15"
d.after = d.after.astype(str)
d.refitted = d.refitted.fillna(0).astype(int)
if (out / "ledger.csv").exists():
    d = d.merge(pd.read_csv(out / "ledger.csv")[["study", "manifest"]], on="study", how="left")
d.loc[
    d.after.eq("over budget"), ["study", "group", "gate", "label", "required", "core_hours"]
].to_csv(out / "over-budget.csv", index=False, lineterminator="\n")
d.to_csv(out / "readings.csv", index=False, lineterminator="\n")
print(d.groupby(["study", "after"]).size().unstack(fill_value=0).to_string())
print(d.groupby("study").refitted.sum().sum(), d.max_replay_error.max(), d.max_base_error.max())


audit = pd.read_csv(out.parent / "audit-groups.csv")
full = audit.merge(d, how="left", on=keys, validate="1:1")
mask = full.after.isna()
full.loc[mask, "reason"] = "outside the new-rule list from the 20-key scan at d68f6ab2"
full.loc[mask, "after"] = "flag does not change the scan reading"
full.loc[mask, "refitted"] = 0
full.loc[mask, "before"] = "scan"
full.loc[mask, "gate"] = full.loc[mask, "group"].str.split("/").str[0]
full.to_csv(out / "audit-screen.csv", index=False, lineterminator="\n")
print(
    "screen",
    len(full),
    "turnable",
    full.smallest_factor.notna().sum(),
    "outside",
    sum(mask & full.smallest_factor.notna()),
)
assert not ((d.before.astype(str) == "True") & (d.after == "False")).any()
