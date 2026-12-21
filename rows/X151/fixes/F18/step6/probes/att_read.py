"""The ATT input read of sparse-arm-support revision F18 (step 6; design review 1, B-1).

Fits fresh draws of the eight E1 cells (``ATT_POOL``) and the three rule 3' cells
(``RULE3_CELLS``) through the step 6 study's own ``run_unit`` and ``one_rep``, on the fresh stream
``SeedSequence([18, 8, seed_root(cell), rep]).spawn(2)`` (dev is 5, held 6, the pilots 7), and
reads them as the declaration's section 5.1 files: rule 1''s bands and the ATT pool's bands of
each E1 cell's ATT, and each rule 3' cell's share at its floor. ``read`` adds them to the held
inputs, applies the filed decision rule and states the forecasts.

Usage, from the cleverly-tmle checkout at the brief's library commit, with ``src`` and the
checkout on ``PYTHONPATH``::

    python <this file> run <shard> <k> <jobs> <out>        # shard in 0..k-1
    python <this file> status <shard> <k> <out>
    python <this file> smoke <reps> <jobs> <out>           # replicates 100,000 on, never read
    python <this file> read <out.json> <root> [<root> ...] [--dev <devatt.json>]
                       [--write-inputs <inputs.json>] [--smoke] [--allow-partial]

``run`` writes ``<out>/<cell>/<a>-<b>.npz`` (units of :data:`UNIT` replicates, atomic, skipped
when present) and stops submitting units once the shard's recorded CPU passes its cap
(:data:`CAP_H`), writing ``<out>/cap-stop-shard-<i>.json``.
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats
from tests.studies import sparse_arm_support as s

STREAM = 8
CELLS = (*s.ATT_POOL, *s.RULE3_CELLS)
FRESH_R = 2400
UNIT = 100
#: The smoke's first replicate: far past FRESH_R, so the read never reads a smoke draw.
SMOKE_FIRST = 100_000
#: Each shard's CPU cap, core-hours (both shards: twice this).
CAP_H = 2.5
HELD_N = 600


def fresh_seeds(cell: str, rep: int) -> tuple[np.random.Generator, int]:
    """The fresh stream: the study's ``replicate_seeds`` with ``[18, 8]`` before the root."""
    rng_ss, fold_ss = np.random.SeedSequence([18, STREAM, s.seed_root(cell), rep]).spawn(2)
    random_state = int(fold_ss.generate_state(1, dtype=np.uint32)[0] % (2**31 - 1))
    return np.random.default_rng(rng_ss), random_state


# Every fit in this process (and its forked workers) draws from the fresh stream.
s.replicate_seeds = fresh_seeds


def all_units(first: int = 0, reps: int = FRESH_R) -> list[tuple[str, int, int]]:
    return [
        (c, a, min(first + reps, a + UNIT)) for c in CELLS for a in range(first, first + reps, UNIT)
    ]


def shard_units(i: int, k: int) -> list[tuple[str, int, int]]:
    """Shard ``i`` of ``k`` (0-based): every ``k``-th unit of each cell, so each shard holds
    about half of every cell."""
    return [u for j, u in enumerate(all_units()) if j % k == i]


def spent(root: Path, units: list[tuple[str, int, int]]) -> float:
    total = 0.0
    for c, a, b in units:
        p = s.unit_path(root, c, a, b)
        if p.exists():
            with np.load(p, allow_pickle=False) as z:
                total += float(np.sum(z["cpu"]))
    return total


def meta() -> str:
    m = s.provenance() | {"stream": f"[18, {STREAM}, root, rep]", "read": "att-read"}
    return json.dumps(m)


def run(units: list[tuple[str, int, int]], root: Path, jobs: int, cap_s: float, tag: str) -> int:
    import multiprocessing as mp

    m = meta()
    if not json.loads(m)["head"] or json.loads(m)["dirty"]:
        print(f"refused: the library must be a clean checkout at a commit: {m}", flush=True)
        return 2
    todo = [u for u in units if not s.unit_path(root, *u).exists()]
    used = spent(root, units)
    print(
        f"{time.strftime('%H:%M:%S')} {tag}: {len(todo)} of {len(units)} units to run, "
        f"{used / 3600:.2f} core-h spent, cap {cap_s / 3600:.2f}; {m}",
        flush=True,
    )
    pool = mp.get_context("fork").Pool(jobs, maxtasksperchild=20)
    pending: list[Any] = []
    stopped: list[tuple[str, int, int]] = []
    queue = list(todo)
    while queue or pending:
        while queue and len(pending) < jobs:
            if used >= cap_s:
                stopped, queue = list(queue), []
                break
            u = queue.pop(0)
            pending.append(pool.apply_async(s.run_unit, ((str(root), *u, m),)))
        time.sleep(0.5)
        for r in [r for r in pending if r.ready()]:
            pending.remove(r)
            name, a, b, cpu, n_err, what = r.get()
            used += cpu
            print(
                f"{time.strftime('%H:%M:%S')} {name} {a}-{b} {what} cpu/rep "
                f"{cpu / (b - a):.3f}s errors {n_err}; shard {used / 3600:.2f} core-h",
                flush=True,
            )
    pool.close()
    pool.join()
    if stopped:
        path = root / f"cap-stop-{tag.replace(' ', '-')}.json"
        path.write_text(json.dumps({"units": stopped, "core_h": used / 3600}) + "\n")
        print(f"cap stop: {len(stopped)} units left, written to {path}", flush=True)
    print(f"{time.strftime('%H:%M:%S')} {tag} finished, {used / 3600:.2f} core-h", flush=True)
    return 0


# ---------------------------------------------------------------------------------- the read
def load(roots: list[Path], allow_partial: bool, smoke: bool) -> tuple[dict[str, Any], set[str]]:
    """Each cell's replicates from every root; refuses duplicates, mixed heads or streams."""
    data: dict[str, Any] = {}
    heads: set[str] = set()
    for c in CELLS:
        files = sorted(f for r in roots for f in (r / c).glob("*.npz"))
        if not files:
            if allow_partial:
                continue
            raise SystemExit(f"{c}: no units under {roots}")
        zs = [np.load(f, allow_pickle=False) for f in files]
        for z in zs:
            mt = json.loads(str(z["meta"]))
            heads.add(mt["head"])
            if mt.get("stream") != f"[18, {STREAM}, root, rep]" or mt.get("dirty"):
                raise SystemExit(
                    f"{c}: unit from stream {mt.get('stream')}, dirty {mt.get('dirty')}"
                )
            if mt.get("pins") != s.PINS:
                raise SystemExit(f"{c}: unit at pins {mt.get('pins')}")
        reps = np.concatenate([z["reps"] for z in zs])
        lo, hi = (SMOKE_FIRST, SMOKE_FIRST + 10**6) if smoke else (0, FRESH_R)
        if len(set(reps.tolist())) != len(reps) or not ((reps >= lo) & (reps < hi)).all():
            raise SystemExit(f"{c}: duplicate or foreign replicates")
        if not smoke and not allow_partial and len(reps) != FRESH_R:
            raise SystemExit(f"{c}: {len(reps)} replicates, expected {FRESH_R}")
        data[c] = {k: np.concatenate([z[k] for z in zs]) for k in zs[0].files if k != "meta"}
    if len(heads) > 1:
        raise SystemExit(f"units from more than one library commit: {sorted(heads)}")
    return data, heads


def fresh_counts(data: dict[str, Any]) -> dict[str, Any]:
    """The filed readings of the fresh draws (declaration 5.1), and each cell's error count."""
    out: dict[str, Any] = {"att_pool": {}, "att_rule1": {}, "shares": {}, "errors": {}}
    bands = [(lo, hi) for _b, lo, hi in s.ATT_RULE1_BANDS]
    for c, raw in data.items():
        out["errors"][c] = {
            "n": len(raw["errors"]),
            "errored": int(sum(1 for e in raw["errors"] if e)),
        }
        N = len(raw["errors"])
        if c in s.ATT_POOL:
            (n1, x1), (n2, x2) = s.att_pool_counts(data, members={c: 10**9})
            out["att_pool"][c] = {"N": N, "n1": n1, "x1": x1, "n2": n2, "x2": x2}
            got = s.att_pool_counts(data, members={c: 10**9}, bands=bands)
            out["att_rule1"][c] = {
                "N": N,
                "bands": {
                    b: {"n": n, "x": x} for (b, _l, _h), (n, x) in zip(s.ATT_RULE1_BANDS, got)
                },
            }
        if c in s.RULE3_CELLS:
            out["shares"][c] = {}
            cell = s.BY_NAME[c]
            for est in s.ATT4:
                z = s.arrays(cell, raw, est)
                with np.errstate(invalid="ignore"):
                    x = int(np.sum(z["c_lab"] >= cell.floor(est)))
                out["shares"][c][est] = {"N": len(z["c_lab"]), "x": x}
    return out


def add_att_pool(a: dict, b: dict) -> dict:
    return {k: a[k] + b[k] for k in ("N", "n1", "x1", "n2", "x2")}


def add_rule1(a: dict, b: dict) -> dict:
    return {
        "N": a["N"] + b["N"],
        "bands": {
            k: {
                "n": a["bands"][k]["n"] + b["bands"][k]["n"],
                "x": a["bands"][k]["x"] + b["bands"][k]["x"],
            }
            for k in a["bands"]
        },
    }


def combined(base: dict, *parts: dict) -> dict:
    """``base`` (the inputs JSON) with each part's E1 and rule 3' readings added."""
    out = json.loads(json.dumps(base))
    for part in parts:
        for c, d in part["att_pool"].items():
            out["att_pool"][c] = add_att_pool(out["att_pool"][c], d)
        for c, d in part["att_rule1"].items():
            out["att_rule1"][c] = add_rule1(out["att_rule1"][c], d)
        for c, ests in part["shares"].items():
            for est, d in ests.items():
                h = out["rule3"]["shares"][c][est]
                out["rule3"]["shares"][c][est] = {"N": h["N"] + d["N"], "x": h["x"] + d["x"]}
    return out


def dev_part(path: Path) -> dict:
    """The development block's E1 bands and rule 3' shares (``probes/review1/devatt.json``)."""
    dev = json.loads(path.read_text())["dev"]
    pool = {}
    for c, d in dev["att_rule1"].items():
        b = d["bands"]
        n2 = b["[2F,4F)"]["n"] + b["[4F,inf)"]["n"]
        x2 = b["[2F,4F)"]["x"] + b["[4F,inf)"]["x"]
        pool[c] = {"N": d["N"], "n1": b["[F,2F)"]["n"], "x1": b["[F,2F)"]["x"], "n2": n2, "x2": x2}
    return {"att_pool": pool, "att_rule1": dev["att_rule1"], "shares": dev["shares"]}


def rule1_verdict(inp: dict) -> list[dict]:
    """Rule 1' on the filed counts themselves, as ``att_rule1`` reads the run."""
    rows = []
    for c in s.ATT_POOL:
        for band, _lo, _hi in s.ATT_RULE1_BANDS:
            d = inp["att_rule1"][c]["bands"][band]
            tested = d["n"] >= s.ATT_RULE1_MIN
            p = float(stats.binom.cdf(d["x"], d["n"], s.ATT_RULE1_NULL)) if tested else math.nan
            lo, hi = s.cp(d["x"], d["n"]) if d["n"] else (math.nan, math.nan)
            rows.append(
                {
                    "cell": c,
                    "band": band,
                    "n": d["n"],
                    "x": d["x"],
                    "tested": tested,
                    "coverage": d["x"] / d["n"] if d["n"] else math.nan,
                    "cp99": [lo, hi],
                    "p": p,
                }
            )
    tested = [r for r in rows if r["tested"]]
    for r, rej in zip(tested, s.holm([r["p"] for r in tested], s.ATT_RULE1_ALPHA), strict=True):
        r["rejected"] = rej
    return rows


def rule3_law(inp: dict) -> dict[str, float]:
    sh = inp["rule3"]["shares"]
    f = {c: {e: sh[c][e]["x"] / sh[c][e]["N"] for e in s.ATT4} for c in s.RULE3_CELLS}
    return {
        e: ((f["iid_equal100"][e] + f["iid_equal100_noid"][e]) / 2 + f["ct_equal100"][e]) / 2
        for e in s.ATT4
    }


def plugins(inp: dict) -> dict[str, float]:
    """Rule 1' and rule 3' (a) on the ATT with the filed points taken as the truth."""
    rng = np.random.default_rng([s.POWER_SEED, 18])
    D = s.POWER_DRAWS
    pvals = []
    for c in sorted(s.ATT_POOL):
        rd = inp["att_rule1"][c]
        for band, _lo, _hi in s.ATT_RULE1_BANDS:
            d = rd["bands"][band]
            n = round(d["n"] * s.ATT_POOL[c] / rd["N"])
            if n < s.ATT_RULE1_MIN:
                continue
            x = rng.binomial(n, d["x"] / d["n"], size=D)
            pvals.append(stats.binom.cdf(x, n, s.ATT_RULE1_NULL))
    r1 = float(np.mean(np.min(np.asarray(pvals), axis=0) > s.ATT_RULE1_ALPHA / len(pvals)))
    sh = {}
    for c in s.RULE3_CELLS:
        d = inp["rule3"]["shares"][c]["att"]
        R = s.BY_NAME[c].R
        sh[c] = rng.binomial(R, d["x"] / d["N"], size=D) / R
    law = ((sh["iid_equal100"] + sh["iid_equal100_noid"]) / 2 + sh["ct_equal100"]) / 2
    return {"att_rule1": r1, "rule3a att": float(np.mean(law >= s.RULE3_SHARE))}


def forecast(inp: dict) -> dict[str, Any]:
    """The study's own forecasts on ``inp`` (its ``inputs()`` replaced for the call)."""
    saved = s.inputs
    s.inputs = lambda: inp  # type: ignore[assignment]
    try:
        each = s.forecasts()
        low = {
            k: f.pass_probability for k, f in each.items() if f.pass_probability < s.SIZING_TARGET
        }
        out = {
            "predictive": {k: each[k].pass_probability for k in ("att_rule1", "att_pool")}
            | {f"rule3a {e}": each[f"rule3a {e}"].pass_probability for e in s.ATT4},
            "plugin": plugins(inp),
            "family": s.family(each),
            "below_target": low,
        }
    finally:
        s.inputs = saved
    return out


def read(argv: list[str]) -> None:
    import argparse

    p = argparse.ArgumentParser(prog="att_read.py read")
    p.add_argument("out", type=Path)
    p.add_argument("roots", type=Path, nargs="+")
    p.add_argument("--dev", type=Path)
    p.add_argument("--write-inputs", type=Path)
    p.add_argument("--smoke", action="store_true")
    p.add_argument("--allow-partial", action="store_true")
    a = p.parse_args(argv)
    held = s.inputs()
    for c in s.ATT_POOL:
        if held["att_rule1"][c]["N"] != HELD_N or held["att_pool"][c]["N"] != HELD_N:
            raise SystemExit(f"the inputs' {c} is not the held block alone: already refiled?")
    data, heads = load(a.roots, a.allow_partial, a.smoke)
    fresh = fresh_counts(data)
    hf = combined(held, fresh)
    rows = rule1_verdict(hf)
    law = rule3_law(hf)
    l001 = hf["att_rule1"]["L0.01_noid"]["bands"]["[F,2F)"]
    l001_point = l001["x"] / l001["n"]
    reasons = []
    if any(r.get("rejected") for r in rows):
        reasons.append("rule 1' rejects a band on held + fresh")
    if l001_point < 0.92:
        reasons.append(f"L0.01_noid [F_att, 2F_att) reads {l001_point:.4f} < 0.92")
    if any(v < s.RULE3_SHARE for v in law.values()):
        reasons.append(f"rule 3' (a) law share under 0.99: {law}")
    flagged = {c: e for c, e in fresh["errors"].items() if e["errored"] > s.ERROR_FLAG * e["n"]}
    report: dict[str, Any] = {
        "library": sorted(heads),
        "stream": f"[18, {STREAM}, root, rep]",
        "smoke": a.smoke,
        "fresh": fresh,
        "errors_flagged": flagged,
        "held_plus_fresh": {
            "rule1": rows,
            "rule3a_law": law,
            "L0.01_noid [F,2F)": {
                "n": l001["n"],
                "x": l001["x"],
                "point": l001_point,
                "cp99": list(s.cp(l001["x"], l001["n"])),
            },
            "forecast": forecast(hf),
        },
        "held": {"forecast": forecast(held)},
        "decision": {
            "shortfall": bool(reasons),
            "reasons": reasons,
            "route": "card to Eric" if reasons else "run at E1's R with both forecasts stated",
        },
    }
    if a.dev is not None:
        dhf = combined(held, fresh, dev_part(a.dev))
        report["dev_held_fresh_sensitivity"] = {
            "rule1": [r for r in rule1_verdict(dhf) if r.get("rejected")],
            "rule3a_law": rule3_law(dhf),
            "forecast": forecast(dhf),
        }
    a.out.write_text(json.dumps(s._jsonable(report), indent=1) + "\n")
    print(
        json.dumps(
            s._jsonable({k: report[k] for k in ("library", "errors_flagged", "decision")}), indent=1
        )
    )
    for key in ("held", "held_plus_fresh"):
        print(key, json.dumps(s._jsonable(report[key]["forecast"]), indent=1))
    if a.write_inputs is not None:
        if a.smoke:
            raise SystemExit("--write-inputs refuses a smoke read")
        src = hf["_source"]
        note = (
            " Revision F18's ATT input read (declaration 5.1; design review 1, B-1): the E1 cells"
            " and the rule 3' cells add 2,400 fresh draws each (stream [18, 8, root, rep],"
            f" library {min(heads)[:12]}, rows/X151/fixes/F18/step6/probes/att_read.py),"
            " so N is held + fresh"
        )
        for k in ("att_pool", "att_rule1", "rule3"):
            src[k] = (
                src[k]
                + note
                + ("; D7's four filed cells keep the held block" if k == "att_pool" else "")
            )
            if k == "rule3":
                src[k] += "; iid_equal100_noid's width multiplier stays on held"
        a.write_inputs.write_text(json.dumps(hf, indent=1, sort_keys=True) + "\n")
        print(f"wrote {a.write_inputs}")


def main() -> None:
    cmd, rest = sys.argv[1], sys.argv[2:]
    if cmd == "run":
        i, k, jobs, out = int(rest[0]), int(rest[1]), int(rest[2]), Path(rest[3])
        sys.exit(run(shard_units(i, k), out, jobs, CAP_H * 3600, f"shard {i}"))
    if cmd == "status":
        i, k, out = int(rest[0]), int(rest[1]), Path(rest[2])
        mine = shard_units(i, k)
        done = [u for u in mine if s.unit_path(out, *u).exists()]
        print(
            f"shard {i}/{k}: units {len(done)}/{len(mine)}, replicates "
            f"{sum(b - a for _c, a, b in done)}/{sum(b - a for _c, a, b in mine)}, "
            f"{spent(out, mine) / 3600:.2f} core-h"
        )
        return
    if cmd == "smoke":
        reps, jobs, out = int(rest[0]), int(rest[1]), Path(rest[2])
        units = [(c, SMOKE_FIRST, SMOKE_FIRST + reps) for c in CELLS]
        sys.exit(run(units, out, jobs, math.inf, "smoke"))
    if cmd == "read":
        read(rest)
        return
    raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    main()
