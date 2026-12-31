"""One B member. A failure leaves partial rows and no completion manifest."""

import importlib.machinery
import os
import sys
from pathlib import Path

from schedule import (
    HERE,
    ROOT,
    RUNS,
    b_seed,
    check_env,
    digest,
    dump,
    git,
    index_list,
    settings,
    write,
)

check_env()
mode, method, part, run, folder, nonce = sys.argv[1:]
hashes = settings(mode)
part = int(part)
assert run in RUNS and part in (0, 1)
build = run == "build"
root = ROOT / ("tmle" if build else "base")
assert list(map(Path, sys.path[1:3])) == [root / "src", root]
if mode == "dev" and not build:
    sys.path.append(str(HERE.parent / "build"))
    from overlay import original, overlay

    importlib.machinery.SourceFileLoader.get_code = overlay

import cleverly
import cleverly.longitudinal.estimator as E
from cleverly._inference_status import is_labelled
from cleverly.inference import results as R

if mode == "dev" and not build:
    importlib.machinery.SourceFileLoader.get_code = original
assert Path(cleverly.__file__).resolve().is_relative_to(root / "src")
assert hasattr(E, "_with_incidence") == build
sys.path.append(str(HERE.parent))
import dataclasses as dc
import hashlib
import importlib.metadata as metadata
import platform
from base64 import b64encode
from contextlib import nullcontext
from copy import deepcopy
from unittest.mock import patch

import numpy as np
import psutil
import threadpoolctl
from common import LTMLE, REG, T2, LinearRegression, LogisticRegression
from expected import records, sample, specs


def manifest():
    pools = []
    for obj in threadpoolctl.threadpool_info():
        obj["filepath"] = Path(obj["filepath"]).name
        pools.append(obj)
    pools.sort(key=lambda x: x["filepath"])
    return dict(
        host=hashlib.sha256(platform.node().encode()).hexdigest(),
        cpu=platform.processor() or platform.uname().machine,
        features=sorted(
            k for k, v in np._core._multiarray_umath.__cpu_features__.items() if v
        ),
        kernel=os.environ["OPENBLAS_CORETYPE"],
        pools=pools,
        python=platform.python_version(),
        versions={
            p: metadata.version(p)
            for p in (
                "numpy",
                "scipy",
                "scikit-learn",
                "pandas",
                "joblib",
                "threadpoolctl",
                "psutil",
            )
        },
        threads={
            k: os.environ[k]
            for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
        },
    )


def array(v):
    a = np.asarray(v)
    assert not a.dtype.hasobject
    return [a.dtype.str, list(a.shape), b64encode(a.tobytes()).decode()]


def freeze(v):
    if dc.is_dataclass(v):
        return {
            f.name: freeze(getattr(v, f.name))
            for f in dc.fields(v)
            if f.name != "_incidence"
        }
    if isinstance(v, (list, tuple)):
        return list(map(freeze, v))
    if isinstance(v, dict):
        return [[k, freeze(w)] for k, w in v.items()]
    if isinstance(v, (np.ndarray, np.generic)):
        return array(v)
    if isinstance(v, float):
        return v.hex()
    if isinstance(v, (set, frozenset)):
        return sorted(map(str, v))
    if callable(v):
        return v.__qualname__
    if v is None or isinstance(v, (bool, int, str)):
        return v
    return freeze(vars(v))


def df(v):
    if v is None:
        return None
    if np.isposinf(v):
        return "infinite"
    assert np.isfinite(v)
    return float(v)


def display(k, v):
    if isinstance(v, (int, float, np.number)):
        if k in ("plugin_interval_lower", "plugin_interval_upper") and np.isnan(v):
            return "NaN"
        assert np.isfinite(v), (k, v)
        return float(v)
    return v


def snapshot(e):
    obj = freeze(e)
    standard = {
        k: obj.pop(k)
        for k in ("inference", "support", "psi", "influence_curve", "variance")
    }
    assert standard["inference"] == e.inference
    return dict(
        psi=float(e.psi),
        se=float(e.plugin_std_error),
        variance=array(e.variance),
        curve=array(e.influence_curve),
        status=e.inference,
        shown=bool(e.supplies_inference),
        label=e.support.label,
        support=standard["support"],
        dfs={
            k: df(getattr(e, k))
            for k in (
                "reference_df",
                "small_sample_df",
                "deciding_df",
                "design_df",
                "stamped_df",
                "effective_df",
            )
        },
        rest=digest(obj),
        display={k: display(k, v) for k, v in e.to_dict().items()},
    )


def leaves(estimates):
    return {
        k: [
            [l.path.label, l.cause, l.horizon, l.value, l.level, freeze(l.path)]
            for l in e._incidence
        ]
        for k, e in estimates.items()
    }


def loaded(e, H):
    n = e.node
    if n is None or e.name not in n.loadings.levels or H not in n.loadings.times:
        return False
    j = n.loadings.levels.index(e.name)
    return bool(
        n.gradient[j] == 1
        and np.any(n.loadings.loadings[:, j, n.loadings.times.index(H)] > 0)
    )


def stripped(r):
    def estimates(items):
        return {k: dc.replace(e, _incidence=()) for k, e in deepcopy(items).items()}

    return dc.replace(
        r,
        estimates=estimates(r.estimates),
        repeats=tuple(
            dc.replace(d, estimates=estimates(d.estimates)) for d in r.repeats
        ),
    )


def call(r, m, any_event, key, spec):
    names, func, linear, scale = spec
    if key in ("rmst", "drmst"):
        return r.rmst(m["label"], m["K"] + 1, versus="ctl" if key == "drmst" else None)
    if key.startswith("table/"):
        return r._linear(
            dict(zip(names, linear, strict=True)), name="incidence_total", scale=scale
        )
    if any_event:
        return r.estimates[names[0]]
    if key.startswith("probe"):
        return r.contrast(func, names)
    return r.contrast(func, names, scale=scale)


def point_support(r, key, spec, e):
    # Evaluate the existing support machinery on the comparison fit independently of the screen.
    names = spec[0]
    own = key in ("rmst", "drmst")
    kind = {"rmst": "restricted_mean", "drmst": "restricted_mean_difference"}.get(
        key, "derived"
    )
    parents = R._input_records([r.estimates[k].support for k in names], own)
    support = R.point_contrast_gap(
        R._derived_support(r.estimates, names, own, "point", kind=kind),
        parents,
        custom=True,
    )
    result = dc.replace(e, inference="constant_node_plugin", support=support)
    if own:
        lab = r.config.regimens[0].label
        target = (
            lab,
            "ctl" if key == "drmst" else None,
            None,
            r.data.n_times + 1,
            "rmst",
        )
        result = r._qualify_restricted(
            result, target, dict(zip(names, spec[2], strict=True))
        )
    elif not key.startswith("table/"):
        result = E.with_target_check(result, None)
    return snapshot(result)


def table(r):
    frame = r.incidence_total()
    fields = list(frame)
    return dict(
        fields=fields,
        rows=[
            [None if isinstance(v, float) and np.isnan(v) else v for v in row]
            for row in frame.itertuples(index=False, name=None)
        ],
    )


def fit(d, m, any_event):
    K = m["K"]
    plans = {"one": 1, "ctl": 0} if m["static"] else REG
    options = dict(
        reference="ctl",
        horizons=list(range(1, K + 1)),
        n_folds=1,
        treatment_learner=LogisticRegression(random_state=88004),
        outcome_learner=T2().set_params(random_state=88003),
        random_state=88005,
    )
    options.update(
        dict(survival_model="hazard")
        if method == "hazard"
        else dict(pseudo_learner=LinearRegression())
    )
    outcome = (
        [f"E{h + 1}" for h in range(K)]
        if any_event
        else {c: [f"{c}{h + 1}" for h in range(K)] for c in m["cs"]}
    )
    hooks = []
    if build:
        orig = E._with_incidence

        def watched(data, report, models):
            before = digest(freeze(report.estimates))
            assert not any(leaves(report.estimates).values())
            result = orig(data, report, models)
            after = digest(freeze(result.estimates))
            hooks.append(
                dict(before=before, after=after, records=leaves(result.estimates))
            )
            assert before == after == digest(freeze(report.estimates))
            return result

    with patch.object(E, "_with_incidence", watched) if build else nullcontext():
        r = LTMLE(plans, **options).fit(
            d, outcome=outcome, treatment="A", baseline=["W"], weights="wt"
        )
    assert len(hooks) == int(build)
    if build:
        assert E._with_incidence is orig
    assert len(r.repeats) == 1
    assert list(r.estimates) == list(records(m, any_event))
    np.testing.assert_array_equal(r.data.treatment[:, 0], d.A)
    resolved = {p.label: array(p.values) for p in r.replay_recipe.plans}
    for p in r.replay_recipe.plans:
        want = (1 if m["static"] else d.W) if p.label == m["label"] else 0
        np.testing.assert_array_equal(p.values[:, 0], want)
    view = stripped(r) if build else deepcopy(r)
    if build:
        assert not any(leaves(view.estimates).values()) and not any(
            leaves(view.repeats[0].estimates).values()
        )
        assert digest(freeze(view.estimates)) == digest(freeze(r.estimates))
    functions = {}
    for key, spec in specs(m, any_event).items():
        off = call(view, m, any_event, key, spec)
        base = snapshot(off)
        on = call(r, m, any_event, key, spec)
        functions[key] = dict(
            off=base,
            on=snapshot(on),
            point=None if any_event else point_support(view, key, spec, off),
        )
    return dict(
        converged=bool(r.converged),
        fit_status=r.inference_status,
        labelled=is_labelled(r.inference_status),
        hooks=hooks,
        plans=resolved,
        treatment=array(r.data.treatment),
        weights=array(r.data.weights),
        estimates={k: snapshot(e) for k, e in r.estimates.items()},
        functions=functions,
        carried={k: loaded(e, K) for k, e in r.estimates.items()},
        records=[leaves(r.estimates), leaves(r.repeats[0].estimates)] if build else [],
        tables=[] if any_event else [table(view), table(r)],
    )


def main():
    prefix = Path(folder) / f"{method}-{part}-{run}"
    before = manifest()
    assert np.__version__ == "2.5.5"
    revision = git(root, "rev-parse", "HEAD")
    print(
        run, revision, Path(cleverly.__file__).relative_to(root).as_posix(), flush=True
    )
    np.random.seed(88002)
    indices = index_list(method, mode)
    with prefix.with_suffix(".jsonl").open("x", encoding="utf8", newline="\n") as fh:
        for i in indices:
            seed = b_seed(mode, part, i)
            d, m = sample(seed, method)
            row = dict(
                index=i,
                nonce=nonce,
                run=run,
                part=part,
                method=method,
                input=m,
                causes=fit(d.copy(), m, False),
                any=fit(d.copy(), m, True),
            )
            assert sample(seed, method)[1] == m
            fh.write(dump(row) + "\n")
            fh.flush()
    after = manifest()
    mem = psutil.Process().memory_info()
    peak = getattr(mem, "peak_wset", None)
    if peak is None:
        import resource

        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (
            1 if sys.platform == "darwin" else 1024
        )
    write(
        prefix.with_suffix(".json"),
        dict(
            run=run,
            mode=mode,
            method=method,
            part=part,
            nonce=nonce,
            revision=revision,
            hashes=hashes,
            before=before,
            after=after,
            rows=len(indices),
            peak=peak,
        ),
    )
    print("completed", len(indices), "peak bytes", peak)


if __name__ == "__main__":
    main()
