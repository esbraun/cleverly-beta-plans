"""Current main against J2d rev 9 on the same cells: peak ratio and guard-count equality per family.

Usage: compare_rev9.py REV9.jsonl NEW.jsonl  (run from the D recal dir for fit_families)."""
import collections, json, sys

sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/2026-11-25-j2d-recal")
import fit_families  # noqa: E402

KEYS = ["B", "H", "J", "P", "R", "T", "boot", "censor", "default", "density", "est", "folds", "k", "levels",
        "n_jobs", "outcome", "repeats", "surv", "sim", "n"]
DEFAULTS = dict(J=1, P=2, censor=False, repeats=1, boot=0, n_jobs=1, B=None, k=0, levels=2, surv=False,
                default=False, outcome="glm", density="binned", sim=False)


def key(r):
    r = {**DEFAULTS, **{k: v for k, v in r.items() if v is not None}}
    return tuple(str(r.get(k)) for k in KEYS)


old = {key(r): r for r in map(json.loads, open(sys.argv[1])) if r.get("status") == "ok" and r.get("counts")}
by = collections.defaultdict(list)
diff = collections.Counter()
for r in map(json.loads, open(sys.argv[2])):
    m = old.get(key(r))
    if r.get("status") != "ok" or m is None:
        continue
    fam = fit_families.family(r)
    # Fields main added since rev 9 (n_multiplier, censored, simultaneous, levels, mixed, markov)
    # are left out; the fields rev 9 recorded are compared.
    if any(r["counts"].get(k) != v for k, v in m["counts"].items()):
        diff[(fam, r["n"])] += 1
    by[(fam, r["n"])].append(r["peak"] / m["peak"])
for (fam, n), v in sorted(by.items()):
    v.sort()
    print(f"{fam:28} {n:>7} {len(v):>4} new/rev9 peak min {v[0]:.3f} median {v[len(v)//2]:.3f} max {v[-1]:.3f}"
          f"  rev 9 count fields differ {diff[(fam, n)]}")
