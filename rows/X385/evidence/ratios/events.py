from common import *
import tests.studies.thin_node_supplement as D
import importlib.util
from collections import Counter

spec = importlib.util.spec_from_file_location(
    "finding", root.parents[1] / "evidence-review/x353-overlap/withheld.py"
)
finding = importlib.util.module_from_spec(spec)
spec.loader.exec_module(finding)
names = "light rare rare_mid rare_high rare_low rare_zero unequal swapped".split()


def reproduce():
    for c in names:
        t = Counter()
        for j in range(2):
            t.update(finding.one((c, j)))
        print(c, sorted(t.items()), flush=True)


def fresh(c, j):
    cell = D.CELLS[c]
    f = D.draw(cell, np.random.default_rng([27010121, names.index(c), j]))
    try:
        r = D.fit(cell, f)
    except Exception as exc:
        return [type(exc).__name__, 0, 0, 0, 0, 0, 0, 0, 0] * 3
    out = []
    for h in D.HORIZONS:
        a = r.estimates[D.level_name(h)]
        p = a._before_level or a
        fit = r.fits[f"stay @ t={h}"]
        hit = fit._level_hits
        paid, units = D.added_variance(cell, f, fit, "rule")
        ok = p.supplies_inference
        if ok:
            assert np.isclose(
                p.node.node_variance if p.node else 0.0, paid, rtol=1e-7, atol=1e-14
            )
        out.extend(
            [
                p.inference,
                len(hit),
                int(any("value 1 " in x for x in hit)),
                int(any(f"visit {h}," not in x for x in hit)),
                units,
                int(ok),
                int(ok and p.ci[0] <= D.truth(cell, h) <= p.ci[1]),
                p.psi,
                p.std_error if ok else np.nan,
            ]
        )
    return out


if __name__ == "__main__":
    if sys.argv[1] == "repro":
        with (root / "repro-b.txt").open("w", newline="\n") as sys.stdout:
            reproduce()
    else:
        for c in ["swapped", "unequal"]:
            run("pilot-" + c, 100, lambda j: fresh(c, j))
