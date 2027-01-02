"""Run from the checkout on JOIN and again on the edited tree."""

import json
import math
import pandas as pd
from tests.studies import learned_rule_fold_covariance_properties as fold
from tests.studies import learned_rule_optimal_regret_properties as regret
from tests.unit import test_learned_rule_optimal_regret_design as rt
from tests.unit import test_learned_rule_fold_covariance_design as ft


def emit(*case):
    print(json.dumps(case, default=str, separators=(",", ":")))


grid = next(m.args[1] for m in rt.test_withheld_endpoints.pytestmark if len(m.args[1]) == 14)
counts = sorted(
    {tuple(t[1:]) for t in grid} | {(0, 8, 2, 2), (6, 8, 2, 2), (8, 8, 0, 0), (0, 8, 8, 2)}
)
for mod, test, slug in [(fold, ft, "fold_covariance"), (regret, rt, "optimal_regret")]:

    def decision(r):
        args = (r.property, r.cell) if mod is fold else (r.property,)
        return mod.row_passes(*args, r)

    for mark in test.test_the_gates.pytestmark:
        if mark.name == "parametrize":
            for i, args in enumerate(mark.args[1]):
                emit(slug, "test", i, mod.row_passes(*args[:-1]))
    data = pd.read_csv(f"tests/canonical/learned_rule_{slug}/properties.csv")
    for _, base in data.dropna(subset=["passed"]).iterrows():
        key = (slug, base.property, base.cell)
        ctx = mod.pf.Context(mod.STUDY, pd.DataFrame(), data)
        rule = next((r for r in mod.PROPERTY_RULES if base.property in r.families), None)
        if rule is None:
            continue
        clauses = [c for c in rule.clauses if c.applies(ctx, base)]
        emit(
            *key,
            "saved",
            decision(base),
            [repr(c.read(ctx, base)) for c in clauses],
            [repr(mod.pf._worst(c, ctx, base)) for c in clauses if c.statistic == "S2"],
        )
        for c in clauses:
            if c.statistic != "S2":
                continue
            for h, n, w, k in counts:
                s = n - w
                a, b = rt._ends(h, n)
                u, v = rt._ends(h, s) if s else (math.nan, math.nan)
                row = base.copy()
                for name, val in dict(
                    coverage=h / n,
                    replicates=n,
                    failed_replicates=k,
                    coverage_ci_lower=a,
                    coverage_ci_upper=b,
                    withheld_count=w,
                    shown_replicates=s,
                    shown_coverage=h / s if s else math.nan,
                    shown_ci_lower=u,
                    shown_ci_upper=v,
                    shown_se_ratio=math.nan,
                ).items():
                    row[name] = val
                emit(
                    *key,
                    [h, n, w, k],
                    decision(row),
                    repr(c.read(ctx, row)),
                    repr(c.candidates(ctx, row)),
                    repr(mod.pf._worst(c, ctx, row)),
                )
                if w and s:
                    for edge in (0.92, 0.98):
                        for x in (math.nextafter(edge, 0), edge, math.nextafter(edge, 1)):
                            row["coverage_ci_lower"] = 0.92
                            row["shown_ci_upper"] = x
                            emit(*key, [h, n, w, k], x, decision(row), repr(c.read(ctx, row)))
