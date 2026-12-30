"""Which entries that no property draw flags could still move because of a pilot draw.
usage: pilot_flags.py COUNT_FLOORS_OUT designs|msm DESIGN...
Makes the 400 scaled pilot draws of each key again, at every count of the ladder, and masks them as count_floors.py
does.  Per entry below 40: standing or raised by its property draws; the pilot draws flagged for one of its estimates;
the size laws on which an estimate that is not licensed today could become licensed, that is where every pilot cell of
it above the adequacy ratio holds a flagged draw; and, without that, the flagged cells that read heavy."""
import sys
from pathlib import Path
source = (Path(__file__).parents[1] / "rev3/count_floors.py").read_text().split("for name in sys.argv[2:]:")[0]
table, sys.argv = sys.argv[1], [sys.argv[0], *sys.argv[2:]]
exec(source)
from tests.studies import few_cluster_floor as floor
up = {tuple(x[1:4]): x[5].startswith("flagged at") for x in (l.strip().split(",") for l in open(table)) if x[0] == study and len(x) > 5 and "already" not in x[5]}
P0 = pd.read_csv(f"tests/canonical/few_cluster_longitudinal_{study}/pilot-cells.csv.gz")
P0 = P0[P0.sizes.isin(D.SIZE_LAWS)]
for name in sys.argv[2:]:
    mine = {k: v for k, v in up.items() if k[0] == name}
    if not mine: continue
    design = law.DESIGNS_BY_NAME[name]; OUT[name], RISK[name] = outcomes(design); own = {e.name: e for e in D.estimands(name)}
    c = P0[P0.design == name].copy(); share = {}
    for sizes in D.SIZE_LAWS:
        for j in sorted(c.clusters.unique()):
            got = {}
            for i in range(D.PILOT_REPLICATES):
                for x in flags(design, law.draw(design, int(j), sizes, D.draw_seed(name, sizes, int(j), i, "pilot", seed), latent="scaled")): got[x] = got.get(x, 0) + 1
            share[sizes, j] = got
    def reads(r):
        if study == "designs": return [(own[r.estimand].regimen, own[r.estimand].horizon, own[r.estimand].cause)]
        cause = next((x for x in D.causes(design) if x and x in r.estimand), None)
        return [(g, t, cause) for g in ("rule", "stochastic") for t in D.horizons(design)]
    c["flagged"] = [max(share[r.sizes, r.clusters].get(x, 0) for x in reads(r)) for r in c.itertuples()]
    for (_, family, kind), raised in mine.items():
        g = c[(c.family == family) & (c.kind == kind)]; turn = []
        for (sizes, est), q in g.groupby(["sizes", "estimand"]):
            high = q[q.paired_ratio > floor.ADEQUATE_RATIO]
            if len(high) and (high.flagged > 0).all(): turn.append(f"{est}/{sizes}")
        hot = g[(g.flagged > 0) & ((g.se_kurtosis > 20) | (g.se_spread > 10))]
        print("pilot", study, name, family, kind, "raised" if raised else "stands", int(g.flagged.gt(0).sum()), len(g), len(turn), len(hot), sep=",", flush=True)
