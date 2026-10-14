import sys, json
sys.path.insert(0, "/tmp/claude-0/-home-claude/d3c9fa31-f280-52ea-91c3-af644d46c0fb/scratchpad/x16-replan")
from limits import subset_limits
P = json.loads(sys.argv[1])
print(subset_limits(P, [[], [0], [0, 1], [0, 1, 2], [0, 1, 2, 3], [1, 2]]))
