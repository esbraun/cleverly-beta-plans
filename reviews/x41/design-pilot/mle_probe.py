"""MLE existence probe (design condition b): share of draws where every declared GLM fits."""
import json, sys, time
from pathlib import Path
from joblib import Parallel, delayed
from cleverly.exceptions import DataError
from tests.studies import canonical_sequential_baselines as s
from tests.studies import sequential_baselines_laws as laws
from tests.studies.evidence.seeds import stream_seed

OUT = Path("/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/mle")
FITS = {
    "D2": [("ice", None), ("hajek", None), ("ice", "w"), ("hajek", "w")],
    "D2S": [("ice", None), ("hajek", None)],
    "D2C": [("ice", None), ("hajek", None)],
    "G": [("ice", None), ("hajek", None)],
    "X": [("ice", None), ("hajek", None)],
    "GM": [("ice", None)],
}

def draw(law, n, seed):
    if law in laws.DISCRETE_LAWS:
        f = laws.DISCRETE_LAWS[law].sample(n, seed)
        f["w"] = laws.observation_weight(f["W"])
        return f
    if law == "GM":
        return laws.gm_sample(n, seed)
    return (laws.G if law == "G" else laws.X).sample(n, seed)

def one(law, n, r):
    f = draw(law, n, stream_seed(s.STUDY, "design_mle", law, n, r))
    out = []
    for est, w in FITS[law]:
        try:
            s.fit(est, law, f, weights=w); out.append(0)
        except DataError as e:
            out.append(1)
    return out

if __name__ == "__main__":
    draws = int(sys.argv[1]); sizes = [int(x) for x in sys.argv[2].split(",")]; lawset = sys.argv[3].split(",")
    for law in lawset:
        for n in sizes:
            path = OUT / f"{law}_{n}_{draws}.json"
            if path.exists():
                continue
            t = time.perf_counter()
            res = Parallel(n_jobs=3)(delayed(one)(law, n, r) for r in range(draws))
            fails = [sum(x[i] for x in res) for i in range(len(FITS[law]))]
            anyfail = sum(1 for x in res if any(x))
            path.write_text(json.dumps({"law": law, "n": n, "draws": draws, "fits": FITS[law], "failures": fails, "any": anyfail, "seconds": time.perf_counter() - t}))
            print(law, n, fails, anyfail, round(time.perf_counter() - t, 1), flush=True)
