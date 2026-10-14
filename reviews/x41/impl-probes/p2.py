import sys
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
frame = draw3(300, 5)
for variant in ("gcomp", "hajek", "horvitz_thompson"):
    base, out = fd_check(variant, regimens3("rule"), frame, COLS3, rows=3, g_bounds=(1e-6, 1.0))
    print("rule", variant, base.inference_status, "worst %.2e" % max(o[-1] for o in out))
# g_bounds binding
for variant in ("hajek", "horvitz_thompson"):
    base = fit(variant, regimens3("static"), frame, COLS3, g_bounds=(0.08, 1.0))
    f = base.fits["bc"]
    bind = (f.cumulative != f.cumulative_unbounded)
    print("binding share by node", bind.mean(0))
    base, out = fd_check(variant, regimens3("static"), frame, COLS3, rows=6, g_bounds=(0.08, 1.0))
    print("bound", variant, "worst %.2e" % max(o[-1] for o in out))
    for o in out:
        if o[-1] > 1e-4: print("  ", o)
