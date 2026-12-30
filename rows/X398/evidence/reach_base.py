"""Fit the committed draws that lie nearest the code X337 changed, and measure how near they come.

Run from the root of a tree, tree first on the path:
    reach.py select <out>/keys.json --studies ...      choose the draws (head tree)
    reach.py fit <arm> <out>  [--only near.json]       fit them; `head` also records the approach
A cell's draws are ranked by the committed rows: smallest and largest estimate, smallest and largest standard
error. A key's `approach` is the smallest min(p, 1 - p) of any prediction that a targeting solve starts from
or steps to. The old limit clips below .0005, so a key whose approach stays above .0005, with no floor that
binds, takes the same path in both versions.
"""
import argparse, contextlib, json, math, sys, time, warnings
from pathlib import Path
import numpy as np
from joblib import Parallel, delayed
sys.path.insert(0, "")
import importlib.util as _iu
_sp = _iu.spec_from_file_location("x337_screen", "/home/user/x337-head/tests/diagnostics/x337_outcome_floor/screen.py")
S = _iu.module_from_spec(_sp); sys.modules["x337_screen"] = S; _sp.loader.exec_module(S)
from tests.studies.evidence.manifest import read_rows, row_file_exists
from tests.studies.evidence.registry import registered

A = {"v": math.inf}
def note(p):
    p = np.asarray(p, dtype=float); p = p[np.isfinite(p)]
    if p.size: A["v"] = min(A["v"], float(np.minimum(p, 1 - p).min()))

def instrument():
    from cleverly.fluctuation import iterative as I
    from cleverly.longitudinal import hazard as H
    from cleverly.utils import bounds as B
    F = B.OutcomeFloor
    for name in ("start", "step"):
        old = getattr(F, name)
        def new(self, p, old=old): note(p); return old(self, p)
        setattr(F, name, new)
    for name in ("started", "stepped"):
        old = getattr(I.InitialFit, name)
        def new2(self, floor, old=old):
            note(self.observed)
            with contextlib.suppress(Exception):
                for v in self.arms.values(): note(v)
            return old(self, floor)
        setattr(I.InitialFit, name, new2)
    old_h = H._clip_logits_into
    def new_h(out, eta, bounds, bounded=None):
        e = np.abs(eta[np.isfinite(eta)])
        if e.size: A["v"] = min(A["v"], float(1 / (1 + np.exp(min(e.max(), 700)))))
        return old_h(out, eta, bounds, bounded)
    H._clip_logits_into = new_h

def ranked(record, study):
    """(rank, loop, position) of each chosen key, best first in every cell."""
    want = {}
    for phase, name in S.PHASES:
        if not row_file_exists(record.artifacts / name): continue
        rows, names = S._committed(record, phase, name)
        rows = rows.assign(cell_name=names)[["cell_name", "replicate", "estimate", "std_error"]]
        for cell, g in rows.groupby("cell_name", sort=False):
            g = g[np.isfinite(g["estimate"])]
            lists = [list(g.sort_values(c, ascending=a, kind="stable")["replicate"].head(3)) for c in ("estimate", "std_error") for a in (True, False)]
            own = [r for group in zip(*lists) for r in group] if all(lists) else []
            want[cell] = list(dict.fromkeys(own))
    cells = study.cells(); out = {}
    for name, held in cells.items():
        for cell, reps in want.items():
            if not (cell == name or cell.startswith(name + "/")): continue
            for rank, r in enumerate(reps):
                for rep, loop, pos in held:
                    if rep == r: out[loop, pos] = min(rank, out.get((loop, pos), 99))
    return sorted((rank, l, p) for (l, p), rank in out.items())

def select_one(slug, seconds, budget):
    warnings.filterwarnings("ignore")
    record = next(r for r in registered() if r.slug == slug)
    study = S._held(slug); order = ranked(record, study)
    n = int(max(10, min(400, budget / max(seconds, 1e-3))))
    if len(order) > n:  # equal steps inside the rank that does not fit
        keep, i = [], 0
        for rank in sorted({o[0] for o in order}):
            own = [o for o in order if o[0] == rank]; room = n - len(keep)
            if room <= 0: break
            keep += own if len(own) <= room else [own[k] for k in np.unique(np.linspace(0, len(own) - 1, room).astype(int))]
        order = keep
    return slug, [[l, p] for _, l, p in order], len(study.cells())

def fit_one(arm, root, slug, l, p):
    json.JSONEncoder.default = lambda self, o: sorted(o) if isinstance(o, (set, frozenset)) else str(o)
    warnings.filterwarnings("ignore")
    if arm == "head" and not A.get("on"): instrument(); A["on"] = True
    path = Path(root) / arm / slug / f"{l}-{p:08d}.json"
    if path.exists(): return
    study = S._held(slug); loop = study.loops[l]; key = loop.keys[p]; A["v"] = math.inf
    rec = {"cells": [f"{loop.phase}:{n}" for n in loop.cells_of(key)], "phase": loop.phase, "replicate": int(loop.replicate_of(key))}
    try: rec |= S.fit_key(loop, key)
    except Exception as e: rec |= {"rows": [], "error": f"DEFECT {type(e).__name__}: {e}"[:300]}
    rec["approach"] = A["v"] if arm == "head" else None
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(rec))

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("cmd"); a.add_argument("arg"); a.add_argument("rest", nargs="*"); a.add_argument("--budget", type=float, default=480); a.add_argument("--jobs", type=int, default=4)
    k = a.parse_args()
    if k.cmd == "select":
        times = json.load(open(k.rest[0])); r = Parallel(k.jobs, batch_size=1)(delayed(select_one)(s, t, k.budget) for s, t in times.items())
        json.dump({s: o for s, o, _ in r}, open(k.arg, "w")); print({s: (len(o), c) for s, o, c in r})
    else:
        root = Path(k.rest[0]); keys = json.load(open(k.rest[1] if len(k.rest) > 1 else root / "keys.json"))
        with Parallel(k.jobs, batch_size=1) as pool:
            for s, own in keys.items():
                t = time.time(); size = max(1, math.ceil(len(own) / 16))
                blocks = [own[i:i + size] for i in range(0, len(own), size)]
                pool(delayed(lambda b, s=s: [fit_one(k.arg, root, s, *x) for x in b])(b) for b in blocks)
                print(s, len(own), f"{time.time() - t:.0f}s", flush=True)
