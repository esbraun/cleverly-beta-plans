"""X430. Deterministic conditional enumeration. Run beside union.py."""
from contextlib import redirect_stdout
from io import StringIO
from time import process_time

start = process_time()
with redirect_stdout(StringIO()):
    import union as u

F, q = u.F, u.q
for g, c in [(F(1,2), 2), (F(3,4), 2), (F(3,4), F(8,3)), (F(1,4), 2)]:
    below = misses = extra = 0
    for s,d,t,r in u.laws:
        f, v, today = u.verify(s,d,t,g,c/(s+t))
        union = q*(s+d+t)
        shift = r*(s+d+t)
        pay = min(today, max(float(f), float(v)**.5, float(union)))
        def short(x):
            return x > f and (x-f)**2 > v
        below += short(union)
        misses += short(shift)
        extra += pay < float(shift)-1e-10 and not short(shift)
        assert (pay < float(union)-1e-10) == short(union)
        assert float(f) <= pay <= today
        if (s,d,t,r,g)==(1,2,2,F(9,10),F(1,2)):
            print("eight", today, pay, float(shift))
    print(g, c, len(u.laws), below, misses, extra, flush=True)
