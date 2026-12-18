"""Settle check: the six C1-B mismatches against 16 reference permutations of the dense solver."""
import json, sys, os
from concurrent.futures import ProcessPoolExecutor
OUT = sys.argv[1]
KEYS = [
 ("riesz_regimen", ["regimen_bias", "ladder_n1000", 176, 1000, 3200, 2801169292, 965046311]),
 ("riesz_weak_overlap", ["reported", "severe_n2000", 63, 2000, 3200, 1680307864, 979717454]),
 ("riesz_weak_overlap", ["reported", "severe_n2000", 219, 2000, 3200, 2297634890, 701572382]),
 ("riesz_weak_overlap", ["reported", "severe_n2000", 308, 2000, 3200, 2986146669, 415896889]),
 ("riesz_weak_overlap", ["reported", "severe_n2000", 50, 2000, 3200, 639515533, 2650871455]),
 ("riesz_weak_overlap", ["reported", "severe_n2000", 88, 2000, 3200, 2224203895, 3007269396]),
]
SEEDS = [20261218] + list(range(1, 16))

def one(item):
    study, key = item
    import tests.canonical.riesz_equivalence as h
    h.install()
    task = next(t for t in h.tasks(study) if t.phase == "property" and json.loads(t.name)[2][0][:3] == key[:3])
    draw, fit = h._fitter(task)
    frame = draw()
    outputs = {name: h._pipeline(name, frame, fit) for name in ("streamed", "small", "dense", "reversed")}
    perms = []
    for seed in SEEDS:
        h.PERMUTATION_SEED = seed
        perms.append(h._pipeline("permuted", frame, fit))
    base = h.judge({**outputs, "permuted": perms[0]}, ["streamed", "small"])
    # widen the reference to every permutation: the union of discrete items, the largest gaps
    disc, gaps = set(), {}
    for ref in [outputs["reversed"], *perms]:
        c = h.compare(ref, outputs["dense"])
        disc |= set(c["discrete"]) | set(c["ties"])
        for g, v in c["gaps"].items():
            gaps[g] = max(gaps.get(g, 0.0), v)
    wide = {}
    for name in ("streamed", "small"):
        c = h.compare(outputs[name], outputs["dense"])
        ratios = {g: v / max(gaps.get(g, 0.0), h.FLOOR) for g, v in c["gaps"].items()}
        wide[name] = {"broken": {g: r for g, r in ratios.items() if r > h.FACTOR},
                      "suspects": [d for d in c["discrete"] if d not in disc],
                      "discrete": c["discrete"], "gaps": c["gaps"]}
    per_perm = [h.compare(p, outputs["dense"]) for p in perms]
    est = lambda o: [r.get("estimate") for r in (o["rows"] or [])]
    rec = {"study": study, "key": key, "declared_match": base["match"],
           "wide_match": all(not w["broken"] and not w["suspects"] for w in wide.values()),
           "wide": wide, "reference_discrete": sorted(disc), "reference_gaps": gaps,
           "per_permutation": [{"discrete": p["discrete"], "losses": p["gaps"].get("losses"), "alpha": p["gaps"].get("alpha")} for p in per_perm],
           "estimates": {"streamed": est(outputs["streamed"]), "dense": est(outputs["dense"]), "permuted": [est(p) for p in perms]}}
    with open(os.path.join(OUT, f"{study}-{key[2]}.json"), "w") as f:
        json.dump(h._plain(rec), f, indent=1)
    return study, key[2], rec["declared_match"], rec["wide_match"]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one, KEYS):
            print(r, flush=True)
