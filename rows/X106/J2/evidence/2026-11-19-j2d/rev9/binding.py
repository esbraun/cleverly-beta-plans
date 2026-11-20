"""Rev 10: list the binding fitted cells (draw / peak at most 1.01) per family at N. Usage: binding.py constants.json N GRID.jsonl ..."""
import json, sys
sys.argv, args = sys.argv[:1], sys.argv[1:]
sys.argv += ["/dev/null"] + args[2:]
exec(open(__file__.rsplit("/", 1)[0] + "/fit.py").read().split("print(\"family")[0].replace("json.dump(constants, open(out, \"w\"), indent=1, sort_keys=True)", ""))
G.CONSTANTS.clear(); G.CONSTANTS.update(json.load(open(args[0])))
for r in rows:
    c = counts_of(r)
    if fitted(r) and c.n == int(args[1]):
        ratio = G.draw_bytes(c) / r["peak"]
        if ratio <= 1.01:
            print(c.family, round(ratio, 3), round(r["peak"] / 2**20, 1), json.dumps({k: r[k] for k in ("est", "T", "R", "folds", "H", "J", "P", "B", "k", "outcome") if k in r}))
