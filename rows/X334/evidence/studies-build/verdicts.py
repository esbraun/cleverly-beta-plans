"""Re-read committed rows only with all keys, applying dimensionless changes to the committed SE."""

from audit import gates, out, a, band_rerun, np, pd, sys, tab
from tests.studies.evidence.performance import independent_performance_tests
from tests.studies.evidence.interval_audit import _handed


def summarize(record, rows):
    return record.properties().summarize_properties(_handed(rows)).set_index(["property", "cell"])


def judge(path):
    costs = pd.read_csv(path)
    slug = costs.study.iloc[0]
    record = band_rerun.record_for(slug)
    study = a._load(record)
    groups = {g.key: g for g in study.groups}
    frames = {}
    for file in out.glob(slug + "-*.parquet"):
        d = pd.read_parquet(file)
        if "group" in d and d.study.eq(slug).all():
            frames[d.group.iloc[0]] = d.set_index("rep")
    before = study.committed
    new = None if before is None else before.copy()
    primary = pd.read_csv(record.artifact("performance-tests.csv"))
    primary = primary[primary.implementation == record.implementation].set_index(
        ["scenario", "estimand"]
    )
    res = []
    families = set()
    props = (
        pd.read_csv(record.artifact("properties.csv")).set_index(["property", "cell"])
        if before is not None
        else None
    )
    for x in costs.itertuples():
        key = x.group
        g = groups[key]
        idx = tuple(key.split("/", 1))
        old = (primary if g.kind == "truth" else props).loc[idx]
        row = dict(
            study=slug,
            group=key,
            gate=x.gate,
            required=x.required,
            refitted=0,
            core_hours=x.hours,
            before=old.passed,
            after="open",
            factor=None,
            reason=x.reason,
        )
        res.append(row)
        if x.multiple == False:
            row.update(after="rev 15 stands", reason="single decision", required=0)
            continue
        if gates.loc[(slug, key), "refit"] == "none":
            row.update(after=old.passed, reason="point estimates only", required=0, factor=1.0)
            continue
        if x.gate == "rejection" and key not in frames:
            screen = pd.read_csv(out.parent / "audit-groups.csv").set_index(["study", "group"])
            if (slug, key) in screen.index and pd.isna(screen.loc[(slug, key), "smallest_factor"]):
                row.update(after=old.passed, reason="unchanged even at endless width", required=0)
                continue
        if x.hours > 3:
            row.update(after="over budget")
            continue
        if key not in frames:
            continue
        d = frames[key]
        assert d.index.is_unique and set(d.index) == set(g.rows.index)
        d = d.loc[g.rows.index]
        assert (
            np.isfinite(d[["psi", "base", "std_error", "shipped_lower", "shipped_upper"]])
            .all()
            .all()
            and (d.base > 0).all()
        )
        t = g.rows.truth
        est = g.rows.estimate
        se = g.rows.std_error
        factor = d.std_error / d.base
        lower = est - (d.psi - d.shipped_lower) * se / d.base
        upper = est + (d.shipped_upper - d.psi) * se / d.base
        change = g.rows.copy()
        change["covered"] = ((lower <= t) & (t <= upper)).astype(int)
        change["std_error"] = se * factor
        if "rejected" in change and change.rejected.notna().all():
            change["rejected"] = ((lower > 0) | (upper < 0)).astype(int)
            if a._null_coverage(g, a._z(record.margins.alpha)):
                change["covered"] = 1 - change.rejected
        row.update(
            refitted=len(d),
            factor=factor.mean(),
            flags=int(d.flag.sum()),
            supported=int(d.label.eq("supported").sum()),
            coverage_before=g.rows.covered.mean(),
            coverage_after=change.covered.mean(),
            below=(t < lower).mean(),
            above=(t > upper).mean(),
            bias=(est - t).mean(),
            ratio=change.std_error.mean() / est.std(),
            max_replay_error=abs(d.psi - est).max(),
            max_base_error=abs(d.base - se).max(),
        )
        if g.kind == "truth":
            result = independent_performance_tests(
                change.reset_index(drop=True), record=record, n_jobs=1
            ).iloc[0]
            row.update(after=result.passed, se_upper=result.se_ratio_ci_upper)
        else:
            families.add(idx[0])
            for c in ("std_error", "covered", "rejected"):
                if c in change:
                    new.loc[g.index, c] = change[c].to_numpy().astype(new[c].dtype)
    if families:
        b = summarize(record, before)
        z = summarize(record, new)
        for row in res:
            idx = tuple(row["group"].split("/", 1))
            if row["refitted"] and idx[0] in families:
                row.update(before=b.loc[idx, "passed"], after=z.loc[idx, "passed"])
        for idx in b.index[b.passed.astype(str) != z.passed.astype(str)]:
            print("FLIP", slug, idx, b.loc[idx, "passed"], z.loc[idx, "passed"], flush=True)
    df = pd.DataFrame(res)
    df.to_csv(out / ("read-" + slug + ".csv"), index=False, lineterminator="\n")
    print(slug, df.after.value_counts().to_dict(), flush=True)
    if ((df.before == True) & (df.after == False)).any():
        raise SystemExit("Stop for diagnosis")


if __name__ == "__main__":
    for path in out.glob("cost-*.csv"):
        if len(sys.argv) == 1 or path.stem[5:] in sys.argv[1:]:
            judge(path)
