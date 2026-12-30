from repro import one
from collections import Counter

rows, r, w = one(100005)
print(rows[1])
print(Counter((x.category.__name__, str(x.message)) for x in w))
e = r.estimates["risk_regimen[stay @ t=2]"]
print(e.inference, e.support.label, e.support.reason)
print([x for x in dir(r) if "warn" in x])
print(
    r.summary().to_string()[:1500]
    if hasattr(r.summary(), "to_string")
    else str(r.summary())[:1500]
)
