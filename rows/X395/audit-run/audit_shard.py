"""One of 8 equal parts of the rest of X395's replay of registered studies.

    python audit_shard.py PART [--limit SECONDS]     PART is 0 to 7
    python audit_shard.py --summary                  counts over all parts, and what is missing

Part k takes every eighth key of the 28 unfinished studies, so all parts cost about the same. It calls the
registered draw and fit routines through probes/refit.py `tasks`, unchanged, and reads each risk ratio that the
study asks an interval of. It judges nothing. A second start resumes after the last saved batch.
"""

import argparse
import importlib
import json
import sys
import time
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "probes"))
import numpy as np  # noqa: E402
import refit  # noqa: E402  (installs the reader and one thread)

from cleverly.inference.delta import cornish_fisher_factor  # noqa: E402

PARTS = 8
FINISHED = {11, 12}  # complete in probes/refit*.jsonl
SKIP = {16: 7926}  # keys of riesz-point that probes/refit16.jsonl holds
LAST = [15, 16]  # the two long studies
BATCH = 10


def order():
    rest = [i for i in range(len(refit.studies)) if i not in FINISHED and i not in LAST]
    return rest + LAST


def keys(i):
    s = list(refit.studies.values())[i]
    m = importlib.import_module(s.runner_module)
    p = importlib.import_module(s.properties_module) if s.properties_module else None
    for j, task in enumerate(refit.tasks(i, s, m, p)):
        if j >= SKIP.get(i, 0):
            yield j, *task


def eligible(e):
    return bool(
        e.supplies_inference
        and e.n_clusters == e.n
        and e.reference_df is None
        and not e.curve_t_reference
        and e.replicate is None
        and e.acceleration is not None
        and e.plugin_std_error > 0
    )


def read(rec, group, r, fn):
    refit.found.clear()
    try:
        fn()
    except Exception as error:  # recorded, never hidden
        rec["errors"].append([group, r, type(error).__name__, str(error)[:200]])
        return
    rec["empty"] += not refit.found
    for e in refit.found.values():
        rec["reads"] += 1
        if not eligible(e):
            continue
        rec["eligible"] += 1
        a, s = float(e.acceleration), float(e.plugin_std_error)
        rec["maximum"] = max(rec["maximum"], 2 * abs(a) / s)
        if 2 * abs(a) > s:
            low, high = map(float, e.plugin_interval)
            shift = a * cornish_fisher_factor(float(e.alpha)) * s
            new = [low * float(np.exp(min(0, shift))), high * float(np.exp(max(0, shift)))]
            rec["switches"].append(
                dict(group=group, replicate=r, name=e.name, label=e.support.label, n=e.n,
                     psi=float(e.psi), se=s, a=a, today=[low, high], new=new)
            )


def saved(path):
    if not path.exists():
        return []
    text = path.read_text()
    if text and not text.endswith("\n"):  # a write that a stop cut off
        text = text[: text.rfind("\n") + 1]
        path.write_text(text)
    return [json.loads(line) for line in text.splitlines()]


def run(part, limit):
    path = here / f"part{part}.jsonl"
    done = {}
    for rec in saved(path):
        done[rec["study"]] = done.get(rec["study"], 0) + rec["n"]
    begun = time.time()
    for i in order():
        mine = (k for k in keys(i) if k[0] % PARTS == part)
        rec = None

        def save():
            rec["cpu"] = round(time.process_time() - start, 3)
            rec["maximum"] = round(rec["maximum"], 8)
            with path.open("a", newline="") as f:
                print(json.dumps(rec), file=f)
            for x in rec["switches"]:
                print("switch", i, json.dumps(x), flush=True)
            for x in rec["errors"]:
                print("error", i, x, flush=True)

        for c, (j, group, r, fn) in enumerate(mine):
            if c < done.get(i, 0):
                continue
            if rec is None:
                start = time.process_time()
                rec = dict(study=i, n=0, first=j, last=j, reads=0, empty=0, eligible=0, maximum=0.0,
                           switches=[], errors=[])
            read(rec, group, r, fn)
            rec["n"] += 1
            rec["last"] = j
            if rec["n"] == BATCH:
                save()
                rec = None
                if limit and time.time() - begun > limit:
                    return
        if rec is not None:
            save()
        print("study", i, "done", flush=True)


def summary():
    slugs = list(refit.studies)
    recs = [r for k in range(PARTS) for r in saved(here / f"part{k}.jsonl")]
    print("id study keys expected reads empty eligible peak switches errors cpu_h")
    missing = 0
    for i in order():
        x = [r for r in recs if r["study"] == i]
        want = sum(1 for _ in keys(i))
        n = sum(r["n"] for r in x)
        missing += want - n
        print(i, slugs[i], n, want, *(sum(r[c] for r in x) for c in ("reads", "empty", "eligible")),
              max((r["maximum"] for r in x), default=0), *(sum(len(r[c]) for r in x) for c in ("switches", "errors")),
              round(sum(r["cpu"] for r in x) / 3600, 3))
    print("missing keys", missing)


if __name__ == "__main__":
    q = argparse.ArgumentParser()
    q.add_argument("part", type=int, nargs="?")
    q.add_argument("--limit", type=float, default=0)
    q.add_argument("--summary", action="store_true")
    o = q.parse_args()
    summary() if o.summary else run(o.part, o.limit)
