import sys, json, warnings
from joblib import Parallel, delayed
def one(n, r):
    warnings.simplefilter("ignore")
    from cleverly.exceptions import DataError
    from tests.studies import canonical_sequential_baselines as s
    from tests.studies import sequential_baselines_laws as laws
    from tests.studies.evidence.seeds import stream_seed
    f = laws.D2C.sample(n, stream_seed(s.STUDY, "design_mle", "D2C", n, r))
    out = []
    for est in s.ESTIMATORS:
        try:
            s.fit(est, "D2C", f); out.append(0)
        except DataError:
            out.append(1)
    return out
n = int(sys.argv[1]); draws = int(sys.argv[2])
res = Parallel(n_jobs=2)(delayed(one)(n, r) for r in range(draws))
print(n, draws, [sum(x[i] for x in res) for i in range(3)], sum(any(x) for x in res), flush=True)
json.dump({"n": n, "draws": draws, "fails": [sum(x[i] for x in res) for i in range(3)], "any": sum(any(x) for x in res)}, open(f"/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/mle/D2C_all3_{n}_{draws}.json", "w"))
