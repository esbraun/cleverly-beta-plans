import sys, time; sys.path.insert(0, "/tmp/x165-planreview"); sys.path.insert(0, "/home/user/cleverly-tmle")
import proto
from tests.studies import structural_nested_mean_laws as laws
from tests.studies import canonical_structural_nested_mean as study
names = sys.argv[1].split(","); seeds = range(int(sys.argv[2])); n = int(sys.argv[3])
for name in names:
    mins = []; ming = []; mincnt = []
    for s in seeds:
        t = time.time()
        try:
            study.fit(name, laws.sample(name, n, 1000 + s), random_state=s); ok = "fit"
        except Exception as e:
            ok = f"{type(e).__name__}: {str(e)[:60]}"
        rec = proto.RECORD[-1]
        if s == 0: proto.show(f"{name}/s{s}", rec)
        mins.append(min(r2 for nd in rec for (_, _, _, r2, _) in nd["rows"]))
        ming.append(min(nd["gen"] for nd in rec))
        mincnt.append(min(c for nd in rec for (*_, c) in nd["rows"]))
        if ok != "fit": print("  ", ok)
    print(f"SUMMARY {name} n={n}: min r_k(marginal) {min(mins):.3g}..{max(mins):.3g}; min gen-eig {min(ming):.3g}; min count {min(mincnt)}; {time.time()-t:.1f}s/fit")
