import sys, os, json, sqlite3, gzip, math, warnings, runpy, io
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from contextlib import redirect_stdout

here = Path(__file__).resolve().parent
x = here.parents[1]
review = x / "evidence-review"
third = review / "third-run"
second = review / "second-run"
root = x.parents[2]
data = root / "scratch/data"
r = x / "replay"
os.environ["R"] = str(r)
sys.path[:0] = list(map(str, (r, third, review / "sampled-gates")))
sys.modules["fcntl"] = SimpleNamespace(flock=lambda *_: None, LOCK_EX=1, LOCK_NB=2)
import cleverly

assert Path(cleverly.__file__).resolve() == root / "tmle/src/cleverly/__init__.py"
warnings.filterwarnings("ignore")
mode = sys.argv[1]


def read_db(file, *a, **kw):
    return connect(Path(file).as_uri() + "?mode=ro&immutable=1", uri=True)


connect = sqlite3.connect
if mode in ("gates", "off", "fold"):
    for file in sorted(data.glob("*.sqlite")):
        slug = file.stem
        if mode == "fold" and "fold" not in slug:
            continue
        with read_db(file) as db:
            draws = [json.loads(v) for (v,) in db.execute("select data from draws")]
        flags = [v for v in draws if v["flag"]]
        print(
            slug,
            len(draws),
            len(flags),
            Counter(v["on"].get("earlier", [None, None])[1] for v in draws),
            flush=True,
        )
        for v in flags:
            assert not any(
                str(n) in json.dumps(v)
                for n in (395701, 935201, 39638402, 39638403, 40827031, 41263017)
            )
        sys.argv = ["reader", str(file), slug]
        del draws
        with patch.object(sqlite3, "connect", read_db):
            if mode == "gates":
                import gates, streams

                gates.SLUG = slug
                states = Counter()
                for i, row in enumerate(
                    v for v in streams.gates() if v["study"] == slug
                ):
                    result = gates.read(i)
                    if result:
                        print(*result, flush=True)
                        states[result[-1]] += 1
                print(dict(states), flush=True)
            if mode in ("off", "fold"):
                out = io.StringIO()
                import worker, withheld, streams

                orig = withheld.held
                binding = streams.binding
                refused = Counter()

                def checked(*args):
                    for row in binding(*args):
                        i, phase, key, seed, loop, rows = row
                        match = [
                            v
                            for v in flags
                            if v["index"] == i
                            and v["primary"] == phase
                            and v["key"] == worker.stable(key)
                        ]
                        if match:
                            assert len(match) == 1 and match[0]["seed"] == seed
                            global current
                            current = match[0]
                        yield row

                def record(exc):
                    f = orig(exc)
                    refused[
                        (f.name == current["on"]["withheld"]["name"], f.inference)
                    ] += 1
                    return f

                with (
                    patch.object(streams, "binding", checked),
                    patch.object(withheld, "held", record),
                    redirect_stdout(out),
                ):
                    runpy.run_path(str(third / "off.py"))
                lines = out.getvalue().splitlines()
                expected = third / (
                    "fold-off.out" if "fold" in slug else "optimal-regret-off.out"
                )
                print("same name", refused)
                print(
                    len(lines), Counter(line.split("same seeds ")[-1] for line in lines)
                )
                print(
                    "matches",
                    expected.name,
                    lines == expected.read_text().splitlines(),
                    flush=True,
                )
                print(
                    "same by draw",
                    Counter(lines) == Counter(expected.read_text().splitlines()),
                )
                print(
                    "same by block",
                    sorted(lines, key=lambda s: int(s.split()[0]) // 100)
                    == expected.read_text().splitlines(),
                )
                assert len(lines) == len(flags) and Counter(lines) == Counter(
                    expected.read_text().splitlines()
                )
if mode == "counts":
    import pandas as pd
    from scipy.stats import beta

    for slug, fam, cell in [
        ("learned-rule-fold-covariance", "contrast_calls", "constant_effect__none"),
        ("learned-rule-optimal-regret", "regret_coverage", "covariates_2__value"),
    ]:
        ids = {}
        with read_db(data / (slug + ".sqlite")) as db:
            for (raw,) in db.execute("select data from draws"):
                v = json.loads(raw)
                if [fam, cell] in v["outputs"]:
                    assert v["index"] not in ids
                    ids[v["index"]] = v["flag"]
        assert sorted(ids) == list(range(400))
        path = root / "tmle/tests/canonical" / slug.replace("-", "_")
        frame = pd.read_parquet(
            path / "property-replicates.parquet",
            filters=[("property", "=", fam), ("cell", "=", cell)],
            columns=["replicate", "covered"],
        )
        n = len(frame)
        assert frame.replicate.nunique() == n
        h = int(frame.covered.sum())
        a = sum(ids.values())
        k = math.ceil(n * beta.ppf(0.99, a + 1, 400 - a))
        print(fam, cell, "flags", a, "k", k)
        for u, v in [(h, n), (h - k, n), (h - k, n - k), (min(h, n - k), n - k)]:
            lo, hi = beta.ppf(0.005, u, v - u + 1), beta.ppf(0.995, u + 1, v - u)
            print(
                u,
                v,
                round(lo, 6),
                round(hi, 6),
                bool(lo >= 0.92 and (fam == "contrast_calls" or hi <= 0.98)),
            )

if mode == "plants":
    import test_earlier as t
    import fold_extend as fold
    from importlib import import_module
    import inject, extend

    tm = import_module("cleverly.estimators.tmle")
    name = "ey_learned_rule[learned rule]"

    def arms(*, outcome, hits):
        if outcome is not None:
            hits[0] = [(1.0, 0.0)]
            inject.flags.append("level")

    def build(self, data, **kw):
        extend.probe_codes(arms, outcome=[0], hits={})
        tm.READS_SINK.get().update({name: {0}, "other": {1}})
        return {name: None, "other": None}

    def capture(call):
        try:
            return call()
        except RuntimeError as exc:
            return {"stop": str(exc)}

    for hit, refusal in [(True, None), (False, name), (True, name), (True, "other")]:

        def measured(key, x):
            if hit:
                tm.TMLE._estimates_for(None, None)
            if refusal:
                t.old(name=refusal)
            return [{"estimate": 0.5}]

        loop = dict(draw=lambda _: t.np.random.default_rng(7), fit_one=measured)
        with patch.object(tm.TMLE, "_estimates_for", build):
            driver = capture(
                lambda: dict(key="plant", seed=7, **extend.fit(t.SLUG, "plant", loop))
            )
            local = capture(
                lambda: dict(key="plant", seed=7, **fold.fit("plant", loop))
            )
        print(
            hit,
            refusal,
            "driver",
            driver,
            "review",
            local,
            "diff",
            [
                k
                for k in sorted(driver.keys() | local.keys())
                if driver.get(k) != local.get(k)
            ],
        )
    for status in [
        t.OLD,
        "out_of_range_plugin",
        "constant_arm_cell_plugin",
        "unmeasured_estimand_plugin",
    ]:

        def action():
            t.old(status=status)

        try:
            result = t.draw(action, action)
            t.verify(result)
            print(status, "accepted", result["flag"])
        except RuntimeError:
            print(status, "stopped")
    for msg in ["another reason", "a non-finite estimate or corrupt input"]:

        def refusal():
            t.guard(t.estimate(t.OLD), message=msg)

        print(msg, "stops", "stop" in capture(lambda: t.draw(t.old, refusal)))

    def bad(key, x):
        raise RuntimeError("unrelated X385 hit on earlier refusal wrong")

    print("unrelated", capture(lambda: fold.fit("plant", dict(draw=None, fit_one=bad))))
    with read_db(data / (t.SLUG + ".sqlite")) as db:
        saved = [json.loads(v) for (v,) in db.execute("select data from draws")]
    selected = [
        v for v in saved if v["flag"] or v["on"].get("earlier") or v["index"] % 25 == 7
    ]
    print("check selection", len(selected), sum(v["flag"] for v in selected))
    d = t.draw(flag=True)
    t.verify(d)
    print(
        "other hit flagged",
        d["flag"],
        "mixed pair stops",
        "stop"
        in capture(
            lambda: t.draw(
                on=lambda: t.old(status="constant_arm_cell_plugin"), flag=True
            )
        ),
    )

if mode in ("floor", "ep"):
    import pandas as pd
    from scipy.stats import beta
    from tests.studies.evidence.seeds import stream_seed

    source = data / "second-run"

    def shards(name):
        for f in source.glob(name + "-[0-9]*.jsonl.gz"):
            with gzip.open(f, "rt") as rows:
                yield from map(json.loads, rows)


if mode == "floor":
    from tests.studies import few_cluster_floor_ltmle as floor
    from tests.studies.evidence.performance import _cell
    from cleverly._inference_status import supplies_inference

    copy = (
        (second / "floor_read.py")
        .read_text()
        .replace("/tmp/w/lib", "../tmle")
        .replace("/tmp/w/rep", "../scratch/data")
    )
    out = io.StringIO()
    ns = {}
    with redirect_stdout(out):
        exec(copy, ns)
    print(
        "floor_read matches",
        out.getvalue().splitlines()
        == (second / "floor_read.out").read_text().splitlines(),
    )
    q = ns["q"]
    screen = list(shards(floor.STUDY.slug))
    assert sorted(v["index"] for v in screen) == list(range(1000))
    marked = {v["index"] for v in screen if v["flag"]}
    print("marked", sorted(marked))
    print(
        "off reads",
        Counter(
            tuple(a)
            for v in screen
            if v["flag"]
            for a in v["off"]["reads"]
            if a[0] == q
        ),
    )
    print("supplies", supplies_inference("unmeasured_estimand_plugin"))
    a, b = [
        ns["D"][w].set_index(["estimand", "replicate"]).sort_index()
        for w in ("lib", "bld")
    ]
    assert a.index.equals(b.index) and a.index.is_unique
    for col in ("estimate", "std_error", "truth"):
        assert a[col].equals(b[col])
    assert a.ci_lower.notna().all()
    for e, part in b.reset_index().groupby("estimand"):
        hidden = part.ci_lower.isna()
        if hidden.any():
            assert set(part.replicate[hidden]) == marked
        assert (part.covered == part.truth.between(part.ci_lower, part.ci_upper)).all()
        for label, g in [
            ("base", a.loc[e].reset_index()),
            ("miss", part),
            ("omit", part[~hidden]),
        ]:
            key = (floor.STUDY.implementation, floor.SCENARIO, e)
            seed = stream_seed(floor.STUDY, "performance", *key)
            v = _cell((floor.STUDY, g, key, seed))
            h = int(g.covered.sum())
            print(
                e,
                label,
                h,
                len(g),
                round(beta.ppf(0.005, h, len(g) - h + 1), 6),
                round(v["se_ratio"], 6),
                v["bias_equivalent"],
                v["se_calibrated"],
                v["passed"],
            )
    print(
        "924,925 lower", *[round(beta.ppf(0.005, i, 1001 - i), 6) for i in (924, 925)]
    )

if mode == "ep":
    from tests.studies import learned_rule_ep as ep, learned_rule_ep_properties as props
    from tests.studies.evidence.properties import ratio_intervals
    from tests.studies.evidence import property_failures as pf
    import sampled, streams, worker, extend

    fam, cell = "interval_calibration", "misspecified_limit__declared"
    slug = ep.STUDY.slug
    from hashlib import sha1

    prefix = b"".join(
        (second / "README.md")
        .read_bytes()
        .replace(b"\r\n", b"\n")
        .splitlines(True)[:13]
    )
    oid = sha1(b"blob %d\0" % len(prefix) + prefix).hexdigest()
    print("rule blob", oid)
    assert oid == "93898611177d87541e726dd8ac477ad5434d93d7"
    draws = [v for v in shards(slug) if [fam, cell] in v["cells"]]
    more = list(map(json.loads, (second / "more.jsonl").read_text().splitlines()))
    print("screen, added", len(draws), len(more))
    observed = {v["index"]: v for v in draws + more}
    assert sorted(observed) == list(range(600))
    checked_ids = []

    def check(i, key, seed):
        checked_ids.append(i)
        v = observed[i]
        assert v["key"] == worker.stable(key) and v["seed"] == seed
        on = v.get("on", v)
        assert on["seeds"] == [v["key"][0][5]]
        assert (
            not v["flag"] and not on["hits"] and not on["bands"] and "failure" not in on
        )

    for i, phase, key, seed, loop, rows in streams.binding(slug, 0, 400):
        if any((v["family"], v["cell"]) == (fam, cell) for v in rows):
            check(i, key, seed)
    from itertools import islice

    for token, i, key, seed, loop in islice(
        extend.registered(slug, {(False, fam, cell): "s"}), 200
    ):
        check(i, key, seed)
    assert checked_ids == list(range(600))
    print(
        "queue",
        next(iter(json.loads((source / "queue.json").read_text()).values()))[
            "price_cpu_hours"
        ],
    )
    item = next(
        a
        for a in map(json.loads, (source / "assessment.jsonl").read_text().splitlines())
        if a["row"]["study"] == slug and a["row"]["cell"] == cell
    )
    print("assessment", item["loss"], item["miss"], item["omit"])
    study = sampled.Study(ep, props)
    g = study.ctx.cell(fam, cell)
    err = pf._errors(study.ctx, g)
    m = ep.STUDY.margins
    seed = stream_seed(ep.STUDY, fam, cell)

    def ratio(frame):
        ci = ratio_intervals(
            frame,
            replicates=m.bootstrap_replicates,
            confidence_level=m.confidence_level,
            seed=seed,
            truth_varies=True,
        )["se_ratio"]
        return round(ci.low, 7), round(ci.high, 7)

    n, h = len(g), int(g.covered.sum())
    print("base", n, h, ratio(g))
    for size, alpha in [(400, 0.01), (400, 0.005), (600, 0.005)]:
        k = math.ceil(n * (1 - alpha ** (1 / size)))
        print(
            size, alpha, k, h - k, study.read(item["row"], {(fam, cell): k}), flush=True
        )
        for cut in sampled.ratios(err, g.std_error.to_numpy(), k):
            print("omit", ratio(sampled.remaining(g, cut)), flush=True)

if mode == "seal":
    from hashlib import sha256

    src = data / "second-run"
    seal = json.loads((src / "reduction.json").read_text())
    for file in ("queue.json", "assessment.jsonl"):
        assert sha256((src / file).read_bytes()).hexdigest() == seal[file.split(".")[0]]
    total = hits = 0
    for file in sorted(src.glob("*.jsonl.gz")):
        shard = file.name.removesuffix(".jsonl.gz")
        digest = seal["shards"].get(shard)
        raw = (src / (shard + ".json")).read_bytes()
        if digest:
            assert sha256(raw).hexdigest() == digest
        else:
            assert shard.startswith("few-cluster-floor-cross-fitted-ltmle-")
            print("outside seal", shard)
        meta = json.loads(raw)
        file = src / (shard + ".jsonl.gz")
        assert sha256(file.read_bytes()).hexdigest() == meta["sha256"]
        n = paired = 0
        with gzip.open(file, "rt") as rows:
            for v in map(json.loads, rows):
                n += 1
                if v["flag"]:
                    assert v["on"]["sample_seeds"] == v["off"]["sample_seeds"]
                    paired += 1
        assert n == meta["keys"] and paired == meta["pairs"]
        total += n
        hits += paired
    print("sealed shards, total draws, total flags", len(seal["shards"]), total, hits)
