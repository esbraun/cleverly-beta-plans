"""Run from the library checkout. Arguments are the pilot directory and a fresh output directory."""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
import cleverly
from tests.studies.x334_fits import c, h, hp, m, mp, cells
from tests.studies.evidence.seeds import replicate_seed, stream_seed

print(cleverly.__file__)
src, dst = map(Path, sys.argv[1:3])
dst.mkdir(exist_ok=True)
counts = []


def read(key):
    return (
        pd.read_parquet(src / (key + ".parquet"))
        .sort_values("rep", kind="stable")
        .assign(source=key)
    )


def pilots(key):
    parts = [read(key)]
    if (src / ("extension-" + key + ".parquet")).exists():
        parts.append(read("extension-" + key))
    if key == "double_robustness-both_wrong":
        parts.append(read("extension-overrun"))
    return pd.concat(parts, ignore_index=True)


def save(key, parts):
    d = pd.concat(parts, ignore_index=True)
    if "name" not in d:
        d["name"] = "difference"
    d["rep"] = d.groupby("name", dropna=False, sort=False).seed.transform(
        lambda x: pd.factorize(x)[0]
    )
    for (name, source), b in d.groupby(["name", "source"], sort=False, dropna=False):
        counts.append(
            (
                key,
                name,
                source,
                len(b),
                len(b) - d.loc[b.index].index.isin(d.drop_duplicates(["seed", "name"]).index).sum(),
            )
        )
    d = d.drop_duplicates(["seed", "name"])
    seen = {}
    for _, g in d.groupby("name"):
        keys = g.sort_values("rep").seed.to_numpy()
        assert np.array_equal(seen.setdefault(len(keys), keys), keys), key
    assert d.seed.notna().all()
    for col in ("base", "rejected"):
        if col in d:
            d[col] = d[col].astype(float)
    d.to_parquet(dst / (key + ".parquet"), index=False)


def canonical(module):
    root = Path("tests/canonical") / module.STUDY.slug.replace("-", "_")
    return [
        pd.read_parquet(root / (a + "replicates.parquet")).rename(
            columns={"replicate": "rep", "std_error": "se", "covered": "base"}
        )
        for a in ("", "property-")
    ]


def old(d, s, module, prop):
    seed = lambda i: (
        replicate_seed(module.STUDY, s.label, i)
        if s.family == "primary"
        else prop._seed(s.family, s.label, i)
    )
    seeds = {i: seed(i) for i in range(s.count)}
    return d.assign(seed=d.rep.map(seeds), source="committed " + s.key)


for s in cells(c.STUDY.slug):
    keys = ["primary", "rare_tilt"] if s.label in ("primary", "rare_tilt") else [s.label]
    save(s.key, [pilots(k).assign(cell=s.label) for k in keys])
P, C = canonical(h)
H = pd.read_csv(
    "tests/canonical/hazard_time_varying_multinode/pilot.csv.gz", float_precision="round_trip"
).rename(columns={"replicate": "rep", "estimand": "name", "std_error": "se", "covered": "base"})


def historical(label):
    d = H[H.label == label].copy()
    seeds = {int(i): stream_seed(h.STUDY, "pilot", label, int(i)) for i in d.rep.unique()}
    d["seed"] = d.rep.map(seeds)
    d["source"] = "historical " + label
    d["rejected"] = abs(d.estimate) > hp.CRITICAL * d.se
    assert not d.empty
    return d


diff = historical("fits_differ_multinode")
shared = [diff[diff.name.isin(h.ESTIMANDS["multinode"])]]
for s in cells(h.STUDY.slug):
    k, f = s.label, s.family
    if f == "primary":
        a = old(P.rename(columns={"estimand": "name"}), s, h, hp)
        a["rejected"] = (a.ci_lower > 0) | (a.ci_upper < 0)
        shared.append(a)
    elif f == "interval_calibration":
        prior = historical("calibration_" + k)
        b = read(k)
        b["base"] = (b.lower <= b.truth) & (b.truth <= b.upper)
        b["rejected"] = (b.lower > 0) | (b.upper < 0)
        b.to_parquet(dst / (k + ".parquet"), index=False)
        a = C[C.cell.str.startswith(k + "_") & C.cell.str.endswith("__correctly_specified")].copy()
        a["name"] = a.cell.str.split("__").str[0].map(hp.ESTIMAND)
        a = old(a, s, h, hp)
        if k == "crossfit":
            # Preserve the refused sample at its stream position on both arms.
            a = old(
                a.set_index(["name", "rep"])
                .reindex(
                    pd.MultiIndex.from_product(
                        [a.name.unique(), range(s.count)], names=["name", "rep"]
                    )
                )
                .reset_index(),
                s,
                h,
                hp,
            )
            save(s.key, [a, b[b.name.isin(a.name)], prior[prior.name.isin(a.name)]])
        else:
            shared.extend([a, b, prior[prior.name.isin(b.name)]])
            bands = C[C.property == "simultaneous_coverage"].pivot(
                index="rep", columns="cell", values="base"
            )
            joint = pd.DataFrame(
                {
                    col: ((b[l] <= b.truth) & (b.truth <= b[u])).groupby(b.rep).all()
                    for col, l, u in [
                        ("simultaneous_band", "band_low", "band_high"),
                        ("pointwise_joint_control", "lower", "upper"),
                    ]
                }
            )
            bands.columns = bands.columns.str.split("__").str[-1]
            prior_joint = (
                prior[prior.name.str.startswith("joint_")]
                .pivot(index="rep", columns="name", values="base")
                .rename(
                    columns={
                        "joint_band": "simultaneous_band",
                        "joint_pointwise": "pointwise_joint_control",
                    }
                )
            )
            bands["seed"] = a.groupby("rep").seed.first()
            joint["seed"] = b.groupby("rep").seed.first()
            prior_joint["seed"] = prior.groupby("rep").seed.first()
            pd.concat([bands, joint.astype(int), prior_joint]).drop_duplicates("seed").to_parquet(
                dst / "bands.parquet", index=False
            )
    else:
        if f == hp.DIFFERENCE_FAMILY:
            a = old(C[C.cell.str.endswith("__hazard_fit")], s, h, hp)
            a["name"] = a.cell.str.split("__").str[0].map(hp.ESTIMAND)
            shared.append(a)
            continue
        b = pilots(s.key).rename(columns={"std_error": "se", "covered": "base"})
        a = old(C[C.cell.isin(b.name)].rename(columns={"cell": "name"}), s, h, hp)
        if k in ("both_correct", "n_2000"):
            for t in (a, b):
                t["name"] = t.name.str.split("__").str[0].map(hp.ESTIMAND)
                shared.append(t)
        else:
            if b.name.isna().any():
                lost = b[b.name.isna()]
                b = pd.concat(
                    [b[b.name.notna()], *[lost.assign(name=name) for name in a.name.unique()]]
                )
            parts = [a, b]
            if f == "double_robustness":
                oldfit = historical(
                    "untargeted_outcome_correct_n8000"
                    if k == hp.UNTARGETED_STREAM
                    else "wrong_learner_" + k
                )
                for name, block in a.groupby("name"):
                    arm = hp.ESTIMAND[name.split("__")[0]]
                    rows = oldfit[oldfit.name == arm].copy()
                    if name.endswith("__untargeted"):
                        rows["estimate"] = rows.wrong_plug_in
                    parts.append(
                        rows.assign(
                            name=name, property=block.property.iloc[0], role=block.role.iloc[0]
                        )
                    )
            save(s.key, parts)
fresh = src / "fresh.parquet"
if fresh.exists():
    b = pd.read_parquet(fresh).rename(columns={"est": "estimate", "se": "se", "cov": "base"})
    b["seed"] = [
        int(
            np.random.SeedSequence(
                [33419791, *b"root_n_and_efficiency-n_2000", int(i)]
            ).generate_state(1)[0]
        )
        for i in b.i
    ]
    b["name"] = b.cell.str.split("__").str[0].map(hp.ESTIMAND)
    b["rejected"] = abs(b.estimate) > hp.CRITICAL * b.se
    assert b.seed.nunique() == 2000
    shared.append(b.assign(source="review"))
else:
    print("Missing fresh.parquet, provisional hazard projection")
save("shared", shared)
if "--hazard-only" in sys.argv:
    sys.exit(0)
P, C = canonical(m)
D = mp.committed_pilot().rename(columns={"replicate": "rep", "std_error": "se", "covered": "base"})
for s in cells(m.STUDY.slug):
    k, f = s.label, s.family
    if (
        f not in ("primary", "policy_variance", "interval_calibration", "policy_calibration")
        or k in mp.REPORTING_SETS
    ):
        continue
    b = D[D["set"] == k].copy()
    b["source"] = "historical pilot"
    b["seed"] = b.rep.map({i: mp.pilot_seed(f, k, i) for i in b.rep.unique()})
    smoke = pilots(("primary-" if f == "primary" else "property-") + k)
    if f in ("policy_variance", "policy_calibration"):
        # The cost probes saved the SHIPPED option SE, which includes T on flagged fits.
        verified = pd.read_csv(Path(__file__).with_name("verified.csv")).set_index("seed")
        contrast = smoke.name.str.endswith(("__ate__option", k + "__option"))
        check = verified.loc[smoke.loc[contrast, "seed"]]
        np.testing.assert_allclose(check.stored, smoke.loc[contrast, "se"])
        smoke.loc[contrast, "se"] = check.bare.to_numpy()
    if f == "primary":
        a = P[P.scenario == k].copy()
        a["cell"] = k + "__" + a.estimand
        smoke = smoke.drop_duplicates(["seed", "name"]).copy()
        smoke["cell"] = k + "__" + smoke.name
    else:
        a = C[(C.property == f) & C.cell.str.startswith(k + "__")].copy()
        smoke["cell"] = smoke.name
    a = old(a, s, m, mp)
    parts = []
    for frame in (a, b, smoke):
        frame = frame[frame.cell.isin(b.cell)].copy()
        frame["name"] = frame.cell
        frame["base"] = abs(frame.estimate - frame.truth) <= mp.CRITICAL * frame.se
        if f == "policy_variance":
            w = frame[frame.name.str.endswith("__wald")].set_index(["seed", "name"]).se
            frame = frame[frame.name.str.endswith("__option")].copy()
            frame["curve"] = [
                w.loc[(r.seed, r.name.replace("__option", "__wald"))] for r in frame.itertuples()
            ]
        parts.append(frame)
    if f == "primary" and k in m.LARGE_TWINS:
        # Tail option stores the curve SE on the very same large-sample twin.
        t = next(
            cell for cell in cells(m.STUDY.slug) if cell.family == "tail_option" and cell.label == k
        )
        tail = old(C[(C.property == "tail_option") & C.cell.str.startswith(k + "__")], t, m, mp)
        probes = pilots("property-" + k)
        for q in (tail, probes.assign(cell=probes.name)):
            q = q[q.cell.str.endswith("__wald")].copy()
            q["name"] = (
                k
                + "__"
                + q.cell.str.split("__").str[1].map(dict(zip(("ey", "ate"), m.TWINS[k][0].names)))
            )
            q["base"] = abs(q.estimate - q.truth) <= mp.CRITICAL * q.se
            assert q.name.isin(b.cell).all()
            parts.append(q)
    if k in mp.NOMINAL_SETS | mp.RMS_SETS:
        d = read(k)
        d.to_parquet(dst / (k + ".parquet"), index=False)
        d["name"] = k + np.where(d.name.str.startswith("ate"), "__ate__option", "__ey__option")
        parts.append(d)
    save(s.key, parts)
pd.DataFrame(counts, columns=["pool", "name", "source", "fits", "duplicates"]).to_csv(
    Path(__file__).with_name("fits.csv"), index=False, lineterminator="\n"
)
