import sys
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
frame = draw3(300, 5)
for kind in ("static", "rule", "policy"):
    for variant in ("gcomp", "hajek", "horvitz_thompson"):
        try:
            base, out = fd_check(variant, regimens3(kind), frame, COLS3, rows=3, g_bounds=(1e-6, 1.0))
            worst = max(o[-1] for o in out)
            print(kind, variant, base.inference_status, "worst rel err %.2e" % worst)
            if worst > 1e-4:
                for o in out: print("   ", o)
        except Exception as e:
            print(kind, variant, "ERROR", type(e).__name__, str(e)[:300])
