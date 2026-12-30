"""The 26 frozen cases of rev 4 with the floating-point partition in place of the exact one."""
from h import fparts
import fresh, sys
fresh.projection=fparts
from collections import Counter
for case in sys.argv[1:]:
    c=Counter()
    for i in range(60):
        exp,ini,act,sh,hit,base,bexp,emp,st=fresh.trial(case,i)
        c.update(flat=exp,caught=exp&act,wrong=act&~exp&1,wrongbase=base&~bexp&1,shown=sh,hit=hit,missed_shown=exp&(1-act)&sh,missed_hit=exp&(1-act)&hit)
    print(case,*(f"{k}={c[k]}" for k in ("flat","caught","wrong","wrongbase","missed_shown","missed_hit")),flush=True)
