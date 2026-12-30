"""Report one completed pilot at a time. No registered draw or decision."""

from pilot import out, np, pd
from tests.studies import correlated_contrast_interval as c
from tests.studies import hazard_time_varying_multinode_properties as h
from tests.studies import mtp_policy_variance_properties as m
from scipy.stats import norm


def describe(label, name, x):
    x = x.copy()
    use = x.lost == 0
    u = use & ~x.flag.fillna(False)
    g = use & ~u
    supported = use & (x.label == "supported")
    if label in m.NOMINAL_SETS | m.RMS_SETS:
        x["normal"] = abs(x.estimate - x.truth) <= norm.isf(0.025) * x.se
        x["wald"] = abs(x.estimate - x.truth) <= norm.isf(0.025) * x.curve
    base = (x.lower <= x.truth) & (x.truth <= x.upper)
    shown = (x.lo <= x.truth) & (x.truth <= x.hi)
    err = x.estimate - x.truth
    sd = x.estimate.std()
    d = dict(
        cell=label,
        name=name,
        n=len(x),
        seconds=x.seconds.mean(),
        lost=int((~use).sum()),
        base=base.mean(),
        reported=shown.mean(),
        base_below=((x.truth < x.lower) | ~use).mean(),
        base_above=((x.truth > x.upper) | ~use).mean(),
        below=((x.truth < x.lo) | ~use).mean(),
        above=((x.truth > x.hi) | ~use).mean(),
        flags=g.mean(),
        unflagged=int(u.sum()),
        unflagged_coverage=shown[u].mean(),
        unflagged_below=(x.truth[u] < x.lo[u]).mean(),
        unflagged_above=(x.truth[u] > x.hi[u]).mean(),
        supported=int(supported.sum()),
        supported_coverage=shown[supported].mean(),
        flagged_base=base[g].mean(),
        flagged_reported=shown[g].mean(),
        se_sd=x.se.mean() / sd,
        reported_sd=x.reported.mean() / sd,
        ratio=(x.reported / x.se).mean(),
        shift=err[supported].mean() / x.estimate[supported].std(),
        conditional_se_sd=x.reported[supported].mean() / x.estimate[supported].std(),
        conditional_se_rmse=x.reported[supported].mean() / np.sqrt((err[supported] ** 2).mean()),
    )
    for col in [
        "normal",
        "wald",
        "plain_covered",
        "mover_covered",
        "mover_above",
        "mover_below",
        "wald_above",
        "reverse_above",
    ]:
        if col in x:
            d[col] = x[col].mean()
    if "wide" in x:
        d["wide_factor"] = x.wide.mean()
        d["wide_share"] = (x.wide > 1.3 * (1 + 1e-9)).mean()
    if "length" in x:
        if "none_length" in x:
            d["length"] = (x.length / x.none_length).mean()
        d["mover_length"] = x.mover_length.mean() / x.length.mean()
    return d


def completed():
    for label in dict.fromkeys(
        [
            *c.SIZES,
            "none_hidden",
            "half_hidden",
            "multinode",
            "crossfit",
            *sorted(m.NOMINAL_SETS | m.RMS_SETS),
        ]
    ):
        path = out / (label + ".parquet")
        if not path.exists():
            continue
        x = pd.read_parquet(path)
        if label == "boundaries_ltmle_p4" and x.rep.nunique() < 1000:
            print(label, "pending", x.rep.nunique())
            continue
        assert set(x.rep) == set(range(1000)) and x.seed.nunique() == 1000
        if "name" not in x:
            yield describe(label, "difference", x)
            continue
        for name, y in x.groupby("name"):
            if not name.startswith("ate"):
                continue
            z = y.set_index("rep").reindex(range(1000))
            z["lost"] = z.lost.fillna(1)
            yield describe(label, name, z)
        if label == "multinode":
            a = x.groupby("rep")
            u = a.band_label.first().eq("supported")

            def coverage(lo, hi):
                return ((x[lo] <= x.truth) & (x.truth <= x[hi])).groupby(x.rep).all()

            y = coverage("reported_band_low", "reported_band_high")
            yield dict(
                cell=label,
                name="band",
                n=len(y),
                base=coverage("band_low", "band_high").mean(),
                reported=y.mean(),
                supported=u.sum(),
                supported_coverage=y[u].mean(),
            )


if __name__ == "__main__":
    table = pd.DataFrame(completed())
    table.to_csv(out / "pilots.csv", index=False, lineterminator="\n")
    print(
        table[
            [
                "cell",
                "name",
                "lost",
                "base",
                "reported",
                "flags",
                "supported",
                "unflagged_coverage",
                "ratio",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )
