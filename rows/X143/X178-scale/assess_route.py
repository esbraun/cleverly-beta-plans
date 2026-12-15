"""X178 harness route: a point TMLE fit whose report stage times each assessment operation.

``route_options`` as for ``harness.routes.point_tmle`` (estimand, method, cross_fit, q_bounds), plus
``ops_out``: a JSON path where the report stage writes each operation's wall time and peak RSS
growth. The assessment cache is cleared before each operation, so each one is timed cold. The
default flags only: ``assess()`` with no flags and ``include_retargets=True`` (no refits).
"""
import json, time

from harness.routes import Context, Workload, point_tmle

OPS = (
    ("support", lambda r: r.diagnostics.support()),
    ("nuisance_models", lambda r: r.diagnostics.nuisance_models()),
    ("score_equations", lambda r: r.diagnostics.score_equations()),
    ("influence", lambda r: r.diagnostics.influence()),
    ("validate", lambda r: r.validate()),
    ("run_all", lambda r: r.diagnostics.run_all()),
    ("assess", lambda r: str(r.assess().summary())),
    ("assess_retargets", lambda r: str(r.assess(include_retargets=True).summary())),
)


def build(ctx: Context) -> Workload:
    base = point_tmle(ctx)
    out = ctx.options.get("ops_out")

    def report(result):
        import psutil
        proc = psutil.Process()
        rows = {}
        for name, op in OPS:
            result.assessment_cache.clear()
            rss0 = proc.memory_info().rss
            t = time.perf_counter()
            try:
                op(result)
                status = "ok"
            except Exception as e:  # recorded, not raised: the next op still runs
                status = f"{type(e).__name__}: {str(e)[:200]}"
            rows[name] = {"wall": time.perf_counter() - t, "rss_growth": proc.memory_info().rss - rss0, "status": status}
            if out:
                with open(out, "w") as h:
                    json.dump(rows, h, indent=1)
        return rows

    return Workload(plan=base.plan, fit=base.fit, report=report)
