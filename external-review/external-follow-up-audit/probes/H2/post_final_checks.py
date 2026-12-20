"""Synthetic H2 approval, ledger and table mutations. Never access a live H2 packet."""
from contextlib import chdir
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import post_main as main
from post_main_checks import reject, synthetic_pair
from post_main_plan import KEYS, LABEL, PRICE_RAM, at, pilot, require, select
import post_routes as routes


def approval_checks(f):
    reject(f.approvals, [f.FIRST])
    other = dict(f.FIRST, attempt="scale-post-main-run-b")
    require(len(f.approvals([other])) == 2, "additional order")
    reject(f.approvals, [dict(other, quote=0)])
    reject(f.approvals, [dict(other, rev="bad")])
    reject(f.unique, [("label", 1), ("label", 2)])
    order = [LABEL(k) for k in select("R1:1-2")]
    scripts = {"short.sh": f.FIRST["short_sha256"]}
    inputs = {"example": "fixture"}
    sheet = dict(pin=main.PIN, schema=2, total=PRICE_RAM, scripts=scripts,
                 budget=dict(hours=3), prerequisites=inputs, spec="R1:1-2",
                 cells=[dict(label=k, state="ready") for k in order])
    a = dict(other, quote=1, sha256=main.fingerprint(sheet))
    quote = dict(sha256=a["sha256"], sheet=sheet)
    f.validate_quote(a, quote, sheet, scripts, inputs, order)
    for args in ((None, sheet, scripts, inputs, order),
                 (quote, sheet, {}, inputs, order),
                 (quote, sheet, scripts, {}, order),
                 (quote, sheet, scripts, inputs, order[::-1])):
        reject(f.validate_quote, a, *args)
    edited = dict(sheet, budget=dict(hours=2))
    reject(f.validate_quote, a, dict(quote, sheet=edited), edited, scripts, inputs, order)
    recast = dict(quote, sheet=dict(sheet, budget=dict(hours=3.0)))
    reject(f.validate_quote, a, recast, sheet, scripts, inputs, order)
    with TemporaryDirectory() as tmp, chdir(tmp), patch.object(f, "scripts", return_value=scripts), \
            patch.object(f, "host", return_value=PRICE_RAM):
        folder = main.ROOT / a["attempt"]
        for job in (a["attempt"], a["price_job"]):
            (main.ROOT / job).mkdir(parents=True)
            Path(f"runs/wave-{job}.txt").write_text(f"{main.PIN} {a['rev']}\n")
        main.write(main.ROOT / a["price_job"] / "price.jsonl", quote)
        main.write(folder / "reviewed.json", sheet)
        (folder / "order").write_text("\n".join(order) + "\n")
        d = folder / "decision"
        main.write(d, dict(rev=a["rev"], price=a["sha256"], total=PRICE_RAM))
        items = {folder: dict(decisions=[d])}
        cells = {KEYS[name]: dict(state="measured") for name in order}
        index = {order[0]: items}
        require(f.check_job(a, cells, index, inputs)["decisions"] == 1, "valid prefix")
        reject(f.check_job, a, cells, {order[1]: items}, inputs)
        reject(f.check_job, dict(a, rev="a"*40), cells, index, inputs)
        d.write_text(main.dump(dict(rev="b"*40, price=a["sha256"], total=PRICE_RAM)))
        reject(f.check_job, a, cells, index, inputs)


def order_reconciliation(f):
    """Exercise real order and index discovery before individual quote checks."""
    other = dict(f.FIRST, attempt="scale-post-main-run-b")
    cells = {k: dict(digest="fixture") for k in routes.BASE}
    first = main.ROOT / f.FIRST["attempt"]
    second = main.ROOT / other["attempt"]
    names = [first.name, second.name]
    labels = [LABEL(k) for k in select("R1:1-2")]

    def mismatch():
        check.reset_mock()
        try:
            f.orders(cells)
        except ValueError as exc:
            require(exc.args == ("missing or stale order approval",) and not check.called,
                    "wrong rejection before quote validation")
        else:
            raise ValueError("unmatched approval or order passed")

    with TemporaryDirectory() as tmp, chdir(tmp), patch.object(
            f, "check_job", side_effect=lambda a, *_: a["attempt"]) as check:
        (first / "decisions").mkdir(parents=True)
        (first / "order").write_text(labels[0] + "\n")
        main.write(first / "decisions" / (labels[0] + ".json"), {})
        # No decision in the second attempt. Only its order file identifies it.
        second.mkdir()
        (second / "order").write_text(labels[1] + "\n")
        main.write(f.APPROVALS, other)
        require(f.orders(cells) == names, "two matching approvals")
        f.APPROVALS.unlink()
        mismatch()
        main.write(f.APPROVALS, other)
        (second / "order").unlink()
        mismatch()
        # Also isolate each other discovery route without an approval.
        f.APPROVALS.unlink()
        main.write(second / "reviewed.json", {})
        mismatch()
        (second / "reviewed.json").unlink()
        (second / "decisions").mkdir()
        main.write(second / "decisions" / (labels[1] + ".json"), {})
        mismatch()


def coverage(f):
    cells = {k: dict(label=LABEL(k), key=k, state="measured" if k in routes.BASE or k in f.R1
                     else "pending") for k in [*pilot.SMOKE, *KEYS.values()]}
    jobs = [dict(f.FIRST, decisions=2)]
    counts = f.inventory("r1", cells, jobs, {})
    require(all(c["measured"] == 34 and c["pending"] == 238 for c in counts.values()), "R1 split")
    reject(f.inventory, "final", cells, jobs, {})
    r = next(iter(f.R1))
    cells[r]["state"] = "pending"
    reject(f.inventory, "r1", cells, jobs, {})
    f.inventory("partial", cells, jobs, {})
    cells[r]["state"] = "measured"
    key = at(r, "A")
    cells[key]["state"] = "budget_deferred"
    reject(f.inventory, "partial", cells, jobs, {})
    reject(f.inventory, "r1", cells, jobs, {})
    note = dict(label=LABEL(key), state="budget_deferred", reason="fixture", review="fixture")
    reject(f.inventory, "partial", cells, jobs, f.notes([note]))
    reject(f.notes, [note, note])
    reject(f.notes, [dict(note, label=LABEL(pilot.PILOT[0]))])
    reject(f.notes, [dict(note, total=PRICE_RAM)])
    hold = dict(note, state="forecast_hold", total=PRICE_RAM, host_job="fixture", projection={})
    with patch.object(f, "host", return_value=PRICE_RAM):
        require(f.notes([hold])[LABEL(key)] == hold, "supported hold")
        reject(f.notes, [dict(hold, total=PRICE_RAM+1)])
        reject(f.notes, [dict(hold, total=PRICE_RAM-1)])
    extra = {}
    for k, c in cells.items():
        if c["state"] != "measured":
            c.update(state="budget_deferred", review=dict(note, label=LABEL(k)))
            extra[LABEL(k)] = c["review"]
    f.inventory("final", cells, jobs, extra)
    cells[key]["state"] = "blocked"
    reject(f.inventory, "final", cells, jobs, extra)
    del extra[LABEL(key)], cells[key]["review"]
    cells[key]["decisions"] = [dict(action="blocked")]
    f.inventory("final", cells, jobs, extra)
    cells[key]["decisions"] = [dict(action="start")]
    reject(f.inventory, "final", cells, jobs, extra)
    del cells[key]
    reject(f.inventory, "final", cells, jobs, extra)


def table_checks(f):
    key = ("evalue", "num", "L0", 10000, 100)
    with TemporaryDirectory() as tmp, chdir(tmp):
        synthetic_pair(key)
        env, *rows, end = f.rows(pilot.path(key))
        cell = dict(routes.inspect(key, env, rows, end), label=LABEL(key), key=key,
                    state="measured", decisions=[])
    result = f.summarize(key, cell)
    require(result["warm_ratio"] == 1 and not result["above_one"]
            and result["stages"]["fit"]["totals"]["actual"] == 16, "warm summary")
    fit = rows[1::2]
    tool = rows[2::2]
    for mutant in (dict(warnings={"W": 0}), dict(warnings={"": 1}), dict(calls=True),
                   dict(actual=4.), dict(delta=1), dict(learner=float("inf"))):
        reject(f.stage, [dict(fit[0], **mutant)])
    batches = dict(fit=fit, evalue=tool)
    for invalid in (fit[:-1], fit[::-1], [dict(fit[0], actual=0), *fit[1:]]):
        reject(f.pairs, key, cell, dict(batches, fit=invalid))
    reject(f.pairs, key, dict(cell, warm_ratio=2.), batches)
    calls = [dict(r, wall=r["wall"]*60, refits=60) for r in tool]
    calls[2]["wall"] *= 2
    altered = dict(cell, paired=[dict(ratio=x) for x in (1, 1, 2, 1)])
    result = f.pairs(("refute", *key[1:]), altered, dict(fit=fit, refute=calls))
    require(result["above_one"] == [2] and not result["warm_above_one"], "paired refit ratio")
    changed = deepcopy(cell)
    changed["observed"][1].update(calls=5, warnings={"W": 2})
    require(f.differences(cell, changed) == ["counts", "warnings"], "work change")
    points = [f.axis_point(at(key, c), cell, 3) for c in "PACDN"]
    require(len(routes.segments(points)) == 1, "comparable regime")
    for mid in (changed, dict(state="pending", operation=dict(regime=None, reasons=["pending"]))):
        points[2] = f.axis_point(at(key, "C"), mid, 3)
        groups = routes.segments(points)
        require(len(groups) == 2 and all("withheld" in s["overhead"] for s in groups), "gap")
    require(f.differences(cell, mid) == ["gap"], "missing neighbor")
    all_pending = {k: dict(label=LABEL(k), state="pending", operation=mid["operation"])
                   for k in KEYS.values()}
    tables = list(f.axes(all_pending))
    require(len(tables) == 128 and sum(len(r.get("joint", [])) for r in tables) == 16, "axis rows")


def checks(f):
    approval_checks(f)
    order_reconciliation(f)
    coverage(f)
    table_checks(f)
