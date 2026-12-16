"""X177 scale route: a point TMLE fit, then one diagnostic of this row in the report stage.

``route_options``: everything ``point_tmle`` takes, plus ``diag`` in
``positivity`` (``diagnostics.support()`` and its summary), ``curve`` (the default
``truncation_curve()`` and its summary), ``balance`` (``covariate_balance`` at its default
draws, summary and ``to_frame``), ``balance0`` (``draws=0``), ``sensitivity`` (the default
``sensitivity.run_all()``); ``plot`` draws that object's figure in the plot stage. The report
stage also writes ``diag.json`` (its own wall time and the row count) to the cell folder.
"""
from __future__ import annotations

import json
import os
import time
from typing import Any

from harness.routes import Context, Workload, point_tmle


def _diag(name: str, result: Any) -> Any:
    from cleverly.sensitivity import covariate_balance

    if name == "positivity":
        out = result.diagnostics.support(); str(out.summary()); return out
    if name == "curve":
        out = result.diagnostics.truncation_curve(); str(out.summary()); return out
    if name == "balance":
        out = covariate_balance(result, random_state=0); str(out.summary()); out.to_frame(); return out
    if name == "balance0":
        out = covariate_balance(result, draws=0); str(out.summary()); out.to_frame(); return out
    if name == "sensitivity":
        out = result.sensitivity.run_all(); return out
    raise ValueError(name)


def build(ctx: Context) -> Workload:
    base = point_tmle(ctx)
    name = ctx.options["diag"]
    out_dir = os.environ.get("X177_OUT", ".")
    held: dict[str, Any] = {}

    def report(result: Any) -> Any:
        t0 = time.perf_counter()
        held["obj"] = _diag(name, result)
        wall = time.perf_counter() - t0
        rows = None
        try:
            rows = len(held["obj"].to_frame())
        except Exception:  # noqa: BLE001
            pass
        extra = {}
        if name.startswith("balance"):
            fr = held["obj"].to_frame()
            extra = {"draws": getattr(held["obj"], "draws", None), "reference": getattr(held["obj"], "reference", None)}
        with open(os.path.join(out_dir, f"diag-{name}.json"), "w") as fh:
            json.dump({"diag": name, "wall": wall, "rows": rows, **{k: str(v) for k, v in extra.items()}}, fh)
        return held["obj"]

    def plot(result: Any) -> Any:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        obj = held.get("obj")
        if obj is None or not hasattr(obj, "plot"):
            return None
        out = obj.plot()
        fig = getattr(out, "figure", None) or (out if hasattr(out, "savefig") else plt.gcf())
        fig.canvas.draw()
        plt.close("all")
        return None

    return Workload(plan=base.plan, fit=base.fit, report=report,
                    plot=plot if ctx.options.get("plot") else None)
