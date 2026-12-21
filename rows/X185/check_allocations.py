"""Run from the X185 library root in the locked environment to compare allocation changes."""

from pathlib import Path
import ast, dataclasses, inspect, sys, subprocess

sys.path.insert(0, str(Path.cwd()))
import numpy as np
from tests.unit import (
    test_atmle_streamed as at,
    test_continuous_survival_underflow as st,
)

A, T = at.atmle, st.T


def old(m, name):
    f = Path(m.__file__)
    code = subprocess.check_output(
        ["git", "show", "0702408acf6:" + f.resolve().relative_to(Path.cwd()).as_posix()]
    ).decode("utf8")
    n = next(
        n
        for n in ast.walk(ast.parse(code))
        if isinstance(n, ast.FunctionDef)
        and n.name == name
        and (name != "_assemble" or n.col_offset == 4)
    )
    local = {}
    exec(
        "from __future__ import annotations\n"
        + ast.get_source_segment(code, n).replace("\n        ", "\n    ")
        if name == "_assemble"
        else "from __future__ import annotations\n" + ast.get_source_segment(code, n),
        vars(m),
        local,
    )
    return local[name]


def equal(a, b):
    a, b = np.asarray(a), np.asarray(b)
    assert a.shape == b.shape and a.dtype == b.dtype and a.tobytes() == b.tobytes()


before, after = old(A, "_assemble"), A._RLoss._assemble
prior, current = old(T, "conditional_risk"), T.conditional_risk
assemblies = selections = calls = 0
for k in range(3):
    for kind in ("ordinary", "constant-on-union", "empty", "zero-weight", "far"):
        x, m, r, inner = at._union_fixture(kind, k)
        if kind == "empty":
            x[:, k:] = 1.0
        moments = A._FoldMoments(A._Columns.dense(x), m, r, k, inner)

        def test(f):
            global assemblies, selections
            A._RLoss._assemble = f
            out = []
            for fold in [*moments.folds, None]:
                assemblies += int(f is after)
                p = A._RLoss.from_moments(moments, fold)
                if kind == "empty":
                    assert not p.usable.size
                if kind == "constant-on-union" and fold == 1:
                    assert k + 1 not in p.usable
                out.extend([p.gram, p.linear, p.grid(), p.usable, *p.path(p.grid())])
            selections += int(f is after)
            fit = A.select_working_model(x, m, r, k, inner)
            return out + [getattr(fit, d.name) for d in dataclasses.fields(fit)]

        for a, b in zip(test(before), test(after), strict=True):
            equal(a, b)
print(assemblies, "assemblies and paths,", selections, "CV selections identical")
rng = np.random.default_rng(42)
n, M, Q = 9, 300, 3
for J in (1, 3):
    for count in (0, 4, n):
        jumps = rng.uniform(0.001, 0.01, (2, J, n, M))
        jumps[:, :, :count, ::2] = (1.0 - 1e-8) / J
        survival, incidence = T.curves(jumps)
        assert T.deep_rows(survival).sum() == 2 * count
        target = T.point_weights(np.array([M // 2, M - 2, M - 1]), M)
        problem = T.Problem(
            np.zeros(n, int),
            np.ones((n, M), bool),
            np.zeros((J, n, M), bool),
            np.ones((2, n, M)),
            target,
        )
        light = T.Evaluation(T._EMPTY, T._EMPTY, T._EMPTY, survival, incidence)

        def paired(*args):
            assert all(x.dtype == np.float64 for x in args)
            global calls
            calls += 1
            saved = [x.copy() for x in args]
            a = prior(*args)
            b = current(*args)
            equal(a, b)
            for x, y in zip(args, saved):
                equal(x, y)
            return b

        T.conditional_risk = paired
        T._direction(problem, light, rng.normal(size=2 * J * Q), jumps)
        T._martingale_block(problem, light, jumps, None, 0)
print(calls, "float64 calls matched both caller shapes and inputs unchanged")
for changed in [False, True]:
    print("updated", changed)
    A._RLoss._assemble = after if changed else before
    T.conditional_risk = current if changed else prior
    for f, key, params in [
        (
            at.test_the_fold_moments_are_within_the_lasso_term,
            "packed",
            [(2,), (5,), (10,)],
        ),
        (st.test_the_deep_path_holds_no_more_than_the_memory_model_allows, "cG", [()]),
    ]:
        source = inspect.getsource(f)
        source = source[source.index("def test_") :]
        log = (
            "print(folds,packed,built,assembled)"
            if key == "packed"
            else "print(reach,block,_memory._variation(c,1,G,G,Q)[1])"
        )
        code = source.replace(
            "    assert " + ("packed ==" if key == "packed" else "reach[True] <="),
            "    "
            + log
            + "\n    assert "
            + ("packed ==" if key == "packed" else "reach[True] <="),
            1,
        )
        ns = {}
        exec(code, f.__globals__, ns)
        for args in params:
            try:
                ns[f.__name__](*args)
            except AssertionError as e:
                assert not changed
                import traceback

                print(
                    "rejected",
                    code.splitlines()[
                        traceback.extract_tb(e.__traceback__)[-1].lineno - 1
                    ],
                )
            else:
                assert changed
