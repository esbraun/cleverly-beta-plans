"""X141 p2 C1 held-out confirmation of the amended rule (declared in c1-results.md before it ran).

Run from a cleverly-tmle checkout at 69ac9df02b (the frozen C1 hook):

    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=. \
        python <plans>/rows/X141/p2/c1/confirm/confirm.py OUT [--jobs 4]

Keys: riesz_weak_overlap reported/severe_n2000 replicates 400-799 and riesz_regimen
regimen_bias/ladder_n1000 replicates 400-599. Each key is judged by the declared rule
(``run_task``); a key off it is refitted with ``dense``, ``reversed`` and 16 reorderings
(the declared seed and seeds 1 to 15) and judged against their union (the amended rule).
One JSON file per key in OUT; a relaunch skips the keys already written. ``summary`` at the end.
"""
import argparse, json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor

GROUPS = (("riesz_weak_overlap", "reported", "severe_n2000", 400, 800),
          ("riesz_regimen", "regimen_bias", "ladder_n1000", 400, 600))
SEEDS = [20261218] + list(range(1, 16))


def keys():
    import tests.canonical.riesz_equivalence as h
    found = []
    for study, prop, cell, lo, hi in GROUPS:
        for t in h.tasks(study):
            k = json.loads(t.name)[2]
            if t.phase == "property" and k[0][0] == prop and k[0][1] == cell and lo <= k[0][2] < hi:
                found.append((study, t.name))
    return found


def widen(h, task):
    draw, fit = h._fitter(task)
    frame = draw()
    outputs = {n: h._pipeline(n, frame, fit) for n in ("streamed", "small", "dense", "reversed")}
    refs = [outputs["reversed"]]
    for seed in SEEDS:
        h.PERMUTATION_SEED = seed
        refs.append(h._pipeline("permuted", frame, fit))
    h.PERMUTATION_SEED = SEEDS[0]
    disc, gaps = set(), {}
    for ref in refs:
        c = h.compare(ref, outputs["dense"])
        disc |= set(c["discrete"]) | set(c["ties"])
        for g, v in c["gaps"].items():
            gaps[g] = max(gaps.get(g, 0.0), v)
    arms = {}
    for name in ("streamed", "small"):
        c = h.compare(outputs[name], outputs["dense"])
        ratios = {g: v / max(gaps.get(g, 0.0), h.FLOOR) for g, v in c["gaps"].items()}
        arms[name] = {"broken": {g: r for g, r in ratios.items() if r > h.FACTOR},
                      "suspects": [d for d in c["discrete"] if d not in disc],
                      "discrete": c["discrete"], "gaps": c["gaps"]}
    return {"match": all(not a["broken"] and not a["suspects"] for a in arms.values()),
            "arms": arms, "reference_discrete": sorted(disc), "reference_gaps": gaps}


def one(item):
    study, name = item
    out_dir = os.environ["CONFIRM_OUT"]
    path = os.path.join(out_dir, f"{study}-{json.loads(name)[2][0][2]}.json")
    if os.path.exists(path):
        return None
    import tests.canonical.riesz_equivalence as h
    h.install()
    task = next(t for t in h.tasks(study) if t.name == name)
    try:
        record = h.run_task(task)
        record["amended"] = None if record["match"] else widen(h, task)
    except Exception as error:  # a crash is a failure of the confirmation
        record = {"task": name, "crash": f"{type(error).__name__}: {error}"[:500]}
    with open(path + ".tmp", "w") as f:
        json.dump(h._plain(record), f)
    os.replace(path + ".tmp", path)
    return record.get("match"), (record.get("amended") or {}).get("match")


def summary(out_dir):
    recs = [json.load(open(os.path.join(out_dir, f))) for f in sorted(os.listdir(out_dir)) if f.startswith("riesz_") and f.endswith(".json")]
    s = {"keys": len(recs), "crashed": sum("crash" in r for r in recs),
         "declared_match": sum(bool(r.get("match")) for r in recs),
         "unsettled_keys": sum("unsettled" in (r.get("branches") or []) for r in recs),
         "amended_run": sum(r.get("amended") is not None for r in recs),
         "amended_match": sum(bool((r.get("amended") or {}).get("match")) for r in recs),
         "failed": [r["task"] for r in recs if "crash" in r or (not r.get("match") and not (r.get("amended") or {}).get("match"))],
         "commit": sorted({r.get("commit") for r in recs if r.get("commit")})}
    s["passes"] = s["keys"] == 600 and not s["failed"]
    json.dump(s, open(os.path.join(out_dir, "summary.json"), "w"), indent=1)
    return s


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--jobs", type=int, default=4)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    os.environ["CONFIRM_OUT"] = os.path.abspath(a.out)
    head = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    assert head.startswith("69ac9df02b"), head
    import tests.canonical.riesz_equivalence as h
    if not os.path.exists(os.path.join(a.out, "control.json")):
        result = h.control(__import__("pathlib").Path(a.out))
        assert result["caught"], "the control did not catch every mutation"
    items = keys()
    assert len(items) == 600, len(items)
    with ProcessPoolExecutor(a.jobs) as ex:
        for r in ex.map(one, items):
            if r is not None:
                print(r, flush=True)
    print(json.dumps(summary(a.out), indent=1))
