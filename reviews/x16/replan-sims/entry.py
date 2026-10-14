import sys, json, numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-claude/d3c9fa31-f280-52ea-91c3-af644d46c0fb/scratchpad/x16-replan")
from lawlib import law_b1
from limits import grid_for
from cleverly.learners._l1_logistic import penalty_path
P = json.loads(sys.argv[1]); grid = list(grid_for(P)) + [0.0]
first = {j: [] for j in range(4)}
for d in range(20):
    w, a, *_ = law_b1(2000, np.random.default_rng(5000 + d), P)
    fits = penalty_path(w, a.astype(int), None, grid)
    for j in range(4):
        k = next((k for k, f in enumerate(fits) if j in f.active), None)
        first[j].append(k)
print({f"W{j+1}": (min(v), int(np.median(v)), max(v)) for j, v in first.items()})
print("grid", [round(x, 5) for x in grid])
