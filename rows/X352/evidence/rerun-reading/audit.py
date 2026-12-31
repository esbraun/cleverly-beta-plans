"""Run from the workspace root. Resample saved row indices only."""

from pathlib import Path
import json, re, hashlib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.stats import beta, t

from tests.studies import mediation_incremental as study
from tests.studies import mediation_incremental_properties as declaration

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


def cp(k, n):
    return (
        beta.ppf(0.005, k, n - k + 1) if k else 0,
        beta.ppf(0.995, k + 1, n - k) if k < n else 1,
    )


def boot(labels, x, s):
    key = hashlib.blake2b("\x1f".join(labels).encode(), digest_size=8).digest()
    seed = int(
        np.random.SeedSequence(
            20261342, spawn_key=(int.from_bytes(key, "big"),)
        ).generate_state(1)[0]
    )
    assert seed not in (40827031, 41263017)
    rng = np.random.default_rng(seed)
    z = []
    for _ in range(100):
        i = rng.integers(len(x), size=(100, len(x)))
        sd = x[i].std(axis=1, ddof=1)
        se = s[i].mean(axis=1)
        z.append(np.column_stack([se / sd, sd, se]))
    return np.quantile(np.vstack(z), [0.005, 0.995], axis=0).T


def check(row, **kw):
    for k, v in kw.items():
        assert np.isclose(row[k], v, rtol=1e-10, atol=1e-13), (row.name, k, row[k], v)


def interval(row, k, lo, hi):
    check(row, **{k + "_ci_lower": lo, k + "_ci_upper": hi})


out = []


def stats(r, x, s, cov, labels, ratio):
    n = len(x)
    assert (
        n == r.replicates
        and np.isfinite(x).all()
        and np.isfinite(s).all()
        and (s > 0).all()
    )
    sd = x.std(ddof=1)
    err = x.mean() - truth
    h = t.ppf(0.995, n - 1) * sd / np.sqrt(n)
    eq = abs(err) + h <= sd / 4
    disc = abs(err) - h > sd / 4
    check(
        r,
        bias=err,
        bias_margin=sd / 4,
        coverage=cov.mean(),
        se_ratio=s.mean() / sd,
        bias_equivalent=eq,
    )
    interval(r, "bias", err - h, err + h)
    l, u = cp(cov.sum(), n)
    interval(r, "coverage", l, u)
    a = d = np.nan
    if ratio:
        (a, d), emp, rep = boot(labels, x, s)
        interval(r, "se_ratio", a, d)
        if len(labels) == 2:
            scale = np.sqrt(r.n) / study.EFFICIENCY_BOUNDS[labels[1].split("__")[0]]
            check(r, efficiency_empirical_ratio=scale * sd)
            interval(r, "efficiency_empirical", *(emp * scale))
            interval(r, "efficiency_reported", *(rep * scale))
            check(r, efficiency_reported_ratio=s.mean() * scale)
    out.append([*r.name, n, int(cov.sum()), l, u, a, d, err / sd, h / sd])
    return eq, disc, l, u, a, d


p = csv("performance-tests").set_index(["scenario", "estimand"])
q = csv("summary").set_index(p.index.names)
pr = pd.read_parquet(D / "replicates.parquet")
assert len(pr) == 26400 and len(p) == 22
for key, g in pr.groupby(p.index.names):
    assert sorted(g.replicate) == list(range(1200))
    r = p.loc[key]
    truth = g.truth.iloc[0]
    assert (g.truth == truth).all() and (g.estimate == g.inference_estimate).all()
    assert ((g.ci_lower <= truth) & (truth <= g.ci_upper)).equals(
        g.covered.astype(bool)
    )
    x = g.estimate.to_numpy()
    s = g.std_error.to_numpy()
    eq, _, l, u, a, d = stats(
        r, x, s, g.covered.to_numpy(), ("performance", r.implementation, *key), True
    )
    check(
        r,
        passed=eq and l >= 0.90 and a >= 0.8 and d <= 1.2,
        coverage_valid=l >= 0.90,
        se_calibrated=a >= 0.8 and d <= 1.2,
    )
    out[-1].extend(
        [0, None, None, None, eq and l >= 0.90 and a >= 0.8 and d <= 1.2, "primary"]
    )
    check(
        q.loc[key],
        truth=truth,
        mean_estimate=x.mean(),
        empirical_se=x.std(ddof=1),
        mean_std_error=s.mean(),
        rmse=np.mean((x - truth) ** 2) ** 0.5,
        coverage=g.covered.mean(),
    )
oldpr = pd.read_parquet(
    B / "replicates.parquet", columns=["scenario", "estimand", "replicate", "estimate"]
)
assert pr[oldpr.columns].equals(oldpr)
print("primary critical values")
print(
    pr.assign(z=(pr.ci_upper - pr.estimate) / pr.std_error)
    .groupby("estimand")
    .z.agg(["min", "max"])
)
print("primary", p.passed.sum(), p.standardized_bias.abs().max(), p.coverage.min())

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


def groups(root):
    file = pq.ParquetFile(root / "property-replicates.parquet")
    arrays = {k: np.empty((int(r.replicates), 5)) for k, r in t1.iterrows()}
    offsets = dict.fromkeys(arrays, 0)
    for block in file.iter_batches(32000, use_threads=False):
        frame = block.to_pandas(use_threads=False)
        for key, g in frame.groupby(cols, sort=False):
            r = t1.loc[key]
            for k, v in dict(
                n=r.n,
                requested_replicates=r.replicates + r.failed_replicates,
                failed_replicates=r.failed_replicates,
                role=r.role,
                truth=r.truth,
            ).items():
                assert (g[k] == v).all(), (key, k)
            i = offsets[key]
            arrays[key][i : i + len(g)] = g[
                ["replicate", "estimate", "std_error", "covered", "rejected"]
            ]
            offsets[key] += len(g)
    for key, v in arrays.items():
        assert offsets[key] == len(v)
        yield (
            key,
            pd.DataFrame(
                v, columns=["replicate", "estimate", "std_error", "covered", "rejected"]
            ),
        )


assert (
    digest(Path("tmle/uv.lock"))
    == m["generated_with"]["subject"]["dependency_lock_sha256"]
)
assert m["configuration"] == b["configuration"]
assert csv("equivalence").empty
assert p.passed.equals(csv("performance-tests", B).set_index(p.index.names).passed)
assert len(pr[["ci_lower", "ci_upper"]].dropna()) == 26400
assert set(t1.index) == set(
    (f, c) for f, cells in study.PROPERTY_CELLS.items() for c in cells
)
assert t1.calibration_route.isna().all()
acc = csv("property-failure-accounting").set_index(cols + ["leg"])
assert len(acc) == 12 and acc.leg_passed.all() and acc.gate_passed.all()
w = pd.read_parquet(D / "property-failure-witnesses.parquet")
assert set("/".join(k) for k in w.groupby(cols).groups) == set(lost)
for _, frame in w.groupby(cols):
    assert (
        sorted(frame.replicate) == list(range(2000)) and np.isfinite(frame.value).all()
    )
calibration = {}
pairs = {}
target = {}
draws = {
    "interval_calibration": 8000,
    "calibration_reading": 4000,
    "g_targeting_necessity": 2000,
    "g_targeting_necessity_reading": 2000,
    "power": 1000,
    "type_i_error": 1000,
    "targeting_necessity": 4400,
}


def account(key, x, signed, missing):
    f, c = key
    errors = x - truth
    margin = errors.std(ddof=1) / 4

    def slack(z):
        return (
            signed * z.mean()
            - t.ppf(0.995, len(z) - 1) * z.std(ddof=1) / np.sqrt(len(z))
            - margin
        )

    worst = min(slack(np.append(errors, v)) for v in (errors.min(), errors.max()))
    assert worst > 0
    bound = acc.loc[f, c, "failure bound"]
    check(
        bound,
        requested=2000,
        failed=1,
        allowed=20,
        bound=0.01,
        rate=0.0005,
        complete_case=1,
        worst_case=20,
    )
    check(
        acc.loc[f, c, "bias discriminated on the declared side"],
        complete_case=slack(errors),
        worst_case=worst,
    )
    values = w[(w.property == f) & (w.cell == c)].set_index("replicate").value
    assert sorted(values.index) == list(range(2000))
    v = values.loc[missing]
    z = values.drop(missing)
    check(
        acc.loc[f, c, "informative-failure witness"],
        complete_case=v,
        worst_case=((z < v).sum() + 0.5 * (z == v).sum()) / len(z),
    )
    print("loss slack", c, worst)


seen = set()
changes = []
for (key, g), (old, h) in zip(groups(D), groups(B), strict=True):
    assert key == old and key not in seen, key
    seen.add(key)
    fam, c = key
    r = t1.loc[key]
    n = len(g)
    total = n + r.failed_replicates
    assert r.n == (8000 if fam == "calibration_reading" else 2000)
    if fam.startswith("mediation_robustness"):
        law, arm = c.split("__")[0].split("_")
        assert total == (4400 if arm in study.CONSISTENT[law] else 2000)
    else:
        assert total == draws[fam]
    assert r.role == declaration.role_of(fam, c)
    missing = lost.get("/".join(key))
    assert (
        set(g.replicate) == set(range(total)) - {missing} and g.replicate.is_unique
    ), key
    assert np.array_equal(g.replicate, h.replicate)
    x = g.estimate.to_numpy()
    s = g.std_error.to_numpy()
    truth = r.truth
    assert set(g.covered) <= set([0, 1]) and set(g.rejected) <= set([0, 1])
    if fam == "targeting_necessity":
        label, arm = c.split("__")
        target[label, arm] = g.set_index("replicate").estimate
    if fam == "interval_calibration":
        label, arm = c.split("__")
        calibration[label, arm] = g.set_index("replicate").sort_index()
    delta = abs(x - h.estimate.to_numpy())
    changes.append([fam, c, (delta > 1e-5).sum(), delta.max()])
    eq, disc, l, u, a, d = stats(
        r,
        x,
        s,
        g.covered.to_numpy(),
        key,
        fam in ("interval_calibration", "calibration_reading"),
    )
    check(
        r,
        mean_estimate=x.mean(),
        empirical_se=x.std(ddof=1),
        mean_std_error=s.mean(),
        rejection_rate=g.rejected.mean(),
        bias_discriminated=disc,
    )
    lo, hi = cp(g.rejected.sum(), n)
    interval(r, "rejection", lo, hi)
    control = r.role == "control"
    if r.role == "diagnostic":
        ok = True
    elif fam == "interval_calibration":
        ok = (
            d < 0.93 if control else a >= 0.93 and d <= 1.07 and l >= 0.92 and u <= 0.98
        )
        if not control:
            assert r.calibration_reading == "calibrated"
    elif fam == "power":
        ok = lo >= 0.8
    elif fam == "type_i_error":
        ok = hi <= 0.1 and l >= 0.90
    else:
        ok = disc if control else eq
        if control and fam != "targeting_necessity":
            signed = -1 if c.startswith(("S_q1+b1", "S_q1+p1")) else 1
            assert signed * (x.mean() - truth) > 0
            if missing is not None:
                account(key, x, signed, missing)
            print("control", c, r.bias / r.empirical_se)
    assert ok == r.passed == r.property_passed, key
    out[-1].extend(
        [
            r.failed_replicates,
            g.rejected.sum(),
            lo,
            hi,
            (None if r.role == "diagnostic" else ok),
            r.role,
        ]
    )
assert seen == set(t1.index) and len(lost) == t1.failed_replicates.sum()
for (label, arm), v in target.items():
    if arm == "targeted":
        pairs[label] = abs((v - target[label, "untargeted"]).mean()) / v.std()
assert min(pairs.values()) >= 0.25 and np.allclose(
    t1.loc["targeting_necessity"].targeting_displacement, min(pairs.values())
)
noise = []
for label in study.CALIBRATION_LABELS:
    base = calibration[label, "correctly_specified"]
    shrunk = calibration[label, "shrunken_se_control"]
    noisy = calibration[label, "noise_control"]
    assert shrunk.estimate.equals(base.estimate)
    assert (shrunk.std_error == 0.7 * base.std_error).all()
    assert noisy.std_error.equals(base.std_error)
    noise.append((noisy.estimate - base.estimate).std() / study.efficient_sd(label))
    for control in [shrunk, noisy]:
        bound = 1.959963984540054 * control.std_error
        assert (
            (
                abs(
                    control.estimate
                    - t1.loc[
                        ("interval_calibration", label + "__correctly_specified"),
                        "truth",
                    ]
                )
                <= bound
            )
            == control.covered
        ).all()
        assert ((abs(control.estimate) > bound) == control.rejected).all()
print("noise scale", min(noise), max(noise))
print("displacement", min(pairs.values()))
ch = pd.DataFrame(changes, columns=["family", "cell", "moved", "maximum"])
print(ch.groupby("family").agg({"moved": "sum", "maximum": "max"}))
print("losses", len(lost), "rows", t1.replicates.sum())
print(t1.groupby(["role", "passed"]).size())
pd.DataFrame(
    out,
    columns="family cell n covered cp_lo cp_hi ratio_lo ratio_hi standardized_bias half_width_sd lost rejected reject_lo reject_hi pass role".split(),
).to_csv(E / "checks.csv", index=False, lineterminator="\n")
