from ratios import *
from scipy.stats import beta


def report(name, values):
    n = len(values)
    if not n:
        return
    k = int(sum(values))
    p = k / n
    print(
        name,
        f"{k}/{n} {p:.4f} SE {np.sqrt(p * (1 - p) / n):.4f}",
        f"95% exact {beta.ppf(0.025, k, n - k + 1) if k else 0:.4f}-{beta.ppf(0.975, k + 1, n - k) if k < n else 1:.4f}",
    )


def audit(exclude=()):
    f = pd.read_parquet(repo / "tests/canonical/policy_ratio_interval/rows.parquet")
    for c in cells:
        a = f[f.cell == c].sort_values("index").reset_index(drop=True)
        assert (a["index"] == np.arange(4000)).all() and not a.withheld.any()
        print(c, "prior losses", a.lost.sum())
        report("committed", a.covered.fillna(0))
        paths = [root / (c + ".csv"), *sorted(root.glob("part-" + c + "-*.csv"))]
        data = [pd.read_csv(x, header=None) for x in paths if x.exists()]
        if not data:
            continue
        b = pd.concat(data).set_index(0).sort_index()
        if c in ("shared_rare", "empty_side", "hidden_side", "regimens"):
            assert (
                min(b.index) == 5
                and f"{c} ratio no 5 " in (root / "repro-a.txt").read_text()
            )
            assert not a.lost.iloc[:5].any()
            head = pd.DataFrame(
                {
                    1: 0,
                    2: "base",
                    3: 1,
                    4: a.covered.iloc[:5],
                    5: a.added.iloc[:5],
                    6: a.se.iloc[:5],
                }
            )
            b = pd.concat([head, b])
        assert b.index.is_unique and b.index.isin(a.index).all()
        z = a.loc[b.index]
        if c in exclude:
            b.loc[b[1] > 0, [3, 4]] = 0
        hit = b[1] > 0
        keep = b[3] == 1
        assert (z.covered[keep] == b[4][keep]).all() and not z.lost[keep].any()
        print(
            "max absolute SE difference",
            abs(z.se[keep] - b[6][keep]).max(),
            "on returns",
            abs(z.se[keep & hit] - b[6][keep & hit]).max(),
        )

        print(
            "n",
            len(b),
            "proper",
            hit.sum(),
            "both",
            (b[1] == 3).sum(),
            b[2].value_counts().to_dict(),
        )
        report("returned", b.loc[hit & keep, 4])
        report("without hit", b.loc[~hit, 4])
        report("revised", b[4])
        if len(b) != 4000:
            continue
        for version in ("before", "after"):
            if version == "after":
                a.loc[~keep, "lost"] = 1
            summary, gates = S.gates(c, "ratio", a)
            print(
                version,
                {k: round(float(v), 6) for k, v in summary.items() if k != "labels"},
                "red",
                [k for k, v in gates.items() if not v],
            )
    b = pd.read_csv(root / "attrib.csv", header=None)
    assert list(b[0]) == list(range(100))
    print(
        [x for x in S.READS if x.startswith("paf") or x == "tilt_few"],
        b.sum().tolist()[1:],
    )


if __name__ == "__main__":
    audit(sys.argv[1:])
