"""Independent fixed-input replay for R-120/121. See briefs/R-riesz-witness.md."""
import json
import sys
from collections import Counter
from contextlib import ExitStack
from dataclasses import replace
from functools import wraps

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.bases import Linear
from cleverly.datasets import make_binary_outcome
from cleverly.riesz import DirectRiesz, dictionary, min_distance as md


def observed_fit(effect, options):
    """Forward unchanged. Keep scalar traces only, never an argument, frame or solve."""
    calls, shapes, paths = Counter(), Counter(), []
    levels, checks, solves = [], [], []

    with ExitStack() as stack:
        def listen(owner, name, record=None):
            original = getattr(owner, name)

            @wraps(original)
            def forward(*args, **kw):
                calls[name] += 1
                value = original(*args, **kw)
                if record:
                    record(args, kw, value)
                return value

            stack.callback(setattr, owner, name, original)
            setattr(owner, name, forward)

        def outcome(args, kw, value):
            x = args[1] if len(args) > 1 else kw["X"]
            shapes[tuple(x.shape)] += 1

        def path(args, kw, value):
            grid = sorted(args[1], reverse=True)
            # _path returns before any other path begins.
            paths.append((len(grid), len(levels), len(solves),
                          levels == grid[:len(levels)] and list(value) == grid[:len(solves)]
                          and checks == [True] * len(solves) + [False] * (len(grid) > len(solves))
                          and len(levels) == len(checks)))
            levels.clear()
            checks.clear()
            solves.clear()

        def check(args, kw, value):
            checks.append(bool(value))
            calls["rejected"] += int(not value)

        def solve(args, kw, value):
            solves.append(True)
            calls["converged"] += int(value.converged)

        listen(LogisticRegression, "fit", outcome)
        listen(dictionary, "_ecdf")
        listen(dictionary.StageDictionary, "low_columns")
        listen(md, "penalty_level", lambda a, k, v: levels.append(float(a[2])))
        listen(md.Boundedness, "__call__", check)
        listen(md, "linprog")
        listen(md, "coordinate_descent", solve)
        listen(md, "_path", path)
        result = effect.estimate(**options)

    return result, dict(
        logistic_shapes=[[int(n), int(p), c] for (n, p), c in sorted(shapes.items())],
        logistic_fits=calls["fit"], ecdf=calls["_ecdf"], appendix_start=calls["low_columns"],
        paths=len(paths), slots=sum(g for g, _, _, _ in paths),
        levels=calls["penalty_level"], checks=calls["__call__"], linear_programs=calls["linprog"],
        optimizer_calls=calls["coordinate_descent"], converged=calls["converged"],
        rejected=calls["rejected"],
        never_reached=sum(g - t for g, t, _, _ in paths),
        path_order_ok=bool(paths) and all(ok for _, _, _, ok in paths)
                      and not (levels or checks or solves),
        path_histogram=[[g, t, s, c] for (g, t, s), c in sorted(Counter(
            (g, t, s) for g, t, s, _ in paths).items())],
    )


def run(frame, columns, folds, **extra):
    effect = CausalStudy(frame, design=PointTreatment(
        treatment="A", outcome="Y", adjustment=columns)).identify(ATE())
    options = dict(method="riesz_tmle", n_folds=folds, random_state=0,
                   outcome_learner=LogisticRegression(max_iter=1000), **extra)
    plan = effect.planned_fits(**options)
    result, trace = observed_fit(effect, options)
    direct = result.stacks[0][0].direct
    fits = [fit for m in direct.members for fit in m.fits]
    point = result.estimates["ate"]
    roles = [dict(role=r.role, scope=r.scope, fits=r.fits, bound=r.bound, why=r.why,
                  candidates=r.candidate_fits, minimum=r.min_fits) for r in plan.rows]
    return direct, dict(
        plan=dict(exact=plan.exact, folds=plan.folds, total=plan.total_fits, minimum=plan.min_fits,
                  peak_bytes=plan.peak_bytes, roles=roles,
                  representer=sum(r.fits for r in plan.rows if r.role == "representer")),
        observed=trace, ate=float(point.psi), inference=point.inference, tuning=direct.tuning,
        widths=sorted({d.n_columns for d in direct.dictionaries}),
        stage_records=len(result.stacks[0]),
        shared=all(s.direct is direct for s in result.stacks[0]),
        retained_fits=len(fits), final_converged=sum(bool(f.converged) for f in fits),
        search_converged=sum(bool(f.selection_converged) for f in fits),
        stored_slots=sum(len(f.grid) * (1 + len(f.inner_sizes)) for f in fits),
        infinite_cv_losses=sum(int(np.isinf(f.losses).sum()) for f in fits),
        chosen=[float(f.c1) for f in fits],
    )


def distinct_bytes(arrays):
    """Exact union of simultaneous, dense array payloads, including overlapping slices."""
    spans = []
    for a in arrays:
        if not (a.flags.c_contiguous or a.flags.f_contiguous):
            raise ValueError("cannot price strided data as one span")
        start = a.ctypes.data
        spans.append((start, start + a.nbytes))
    end = size = 0
    for lo, hi in sorted(spans):
        size += max(0, hi - max(end, lo))
        end = max(end, hi)
    return size


def moved(d):
    return replace(d, knots=tuple(np.full_like(k, k.max() + 1) for k in d.knots))


def storage():
    rng = np.random.default_rng(19)
    names = tuple(f"W{i}" for i in range(100))
    frame = pd.DataFrame(rng.uniform(-1, 1, (1000, 100)), columns=names)
    frame["A"] = rng.binomial(1, .5, len(frame))
    frame["Y"] = rng.binomial(1, .5, len(frame))
    direct, info = run(frame, names, 10, representer=DirectRiesz(dictionary=Linear(list(names[:5]))))
    ds, h = direct.dictionaries, direct.history.observed
    arrays = [k for d in ds for k in d.knots]
    size = distinct_bytes(arrays)
    other = [h, *direct.history.states.values(), *(frame[c].to_numpy(copy=False) for c in frame)]
    test = np.arange(8, dtype=float)
    # Rebuild the support arrays from already resident history and training indices.
    same = all(np.array_equal(k, np.sort(h[rows, j]))
               for d, rows in zip(ds, direct.train_rows, strict=True)
               for j, k in enumerate(d.knots))
    widths = dict(history=h.nbytes, outcome=len(h) * 101 * 8, input=len(h) * 102 * 8)
    info["knots"] = dict(
        names_match=tuple(direct.history.names) == names, continuous=[sum(d.continuous) for d in ds],
        train_sizes=[len(x) for x in direct.train_rows], counts=[len(d.knots) for d in ds],
        logical=sum(a.nbytes for a in arrays), distinct=size,
        unselected=sum(k.nbytes for d in ds for name, k in zip(d.names, d.knots)
                       if name not in names[:5]),
        owners=sum(a.flags.owndata and a.base is None for a in arrays),
        distinct_objects=len({id(a) for a in arrays}),
        aliases_data=sum(any(np.shares_memory(k, x) for x in other) for k in arrays),
        reconstructed=same, bytes_per_design=widths,
        equivalents={k: size / value for k, value in widths.items()},
        duplicate_and_overlap_control=distinct_bytes([test[:6], test[:6], test[2:]]) == test.nbytes,
    )
    bare = replace(direct, dictionaries=tuple(replace(d, knots=()) for d in ds))
    info["replay"] = dict(
        same_columns=all(np.array_equal(d.evaluate(h), b.evaluate(h))
                         for d, b in zip(ds, bare.dictionaries, strict=True)),
        same_alphas=all(np.array_equal(bare.evaluate(m.level, state), target)
                        for m in direct.members
                        for state, target in [(None, m.alpha), *m.at.items()]),
        low_columns_change=not np.array_equal(ds[0].low_columns(h), moved(ds[0]).low_columns(h)),
    )
    return dict(seed=19, expected="7200000 disjoint bytes if retained, zero ECDF reads during fit, "
                "equal declared columns and replay without knots, changed appendix helper", **info)


def counts():
    frame = make_binary_outcome(n=300, seed=1)[0]
    names = ("W1", "W2", "W3")
    direct, default = run(frame, names, 2)
    d, h = direct.dictionaries[0], direct.history.observed
    default["knots_change_columns"] = not np.array_equal(d.evaluate(h), moved(d).evaluate(h))
    _, fixed = run(frame, names, 2, representer=DirectRiesz(penalty=1.25))
    _, linear = run(frame, names, 2, representer=DirectRiesz(dictionary=Linear(list(names))))
    return dict(seed=1, expected="144 CV slots, 4 fixed. Exact solve counts should match "
                "optimizer calls. A rejected level can leave lower levels entirely unvisited. "
                "Expect no skips on fixed or Linear, default columns sensitive to changed knots.",
                default=default, fixed=fixed, linear=linear)


if __name__ == "__main__":
    for case, witness in [("R-120", storage), ("R-121", counts)]:
        print(json.dumps(dict(plans=sys.argv[1], case=case, **witness()),
                         allow_nan=False, default=lambda x: x.item()), flush=True)
