"""What a combination or a replay reads if it restarts from the record before the width check.

S0 stands for `before_width` of plan rev 6: the fit's record before the width and target checks.
Run: OMP_NUM_THREADS=1 .venv/bin/python stages.py (cleverly-tmle 40bdbdc3).
"""
from cleverly._support import (
    RATE_CONDITION_SENTENCE, Support, combine_support, qualify_target, registered_rows,
    band_support, replay_support, Classification,
)
from cleverly._support_rows import RESTRICTED_CALIBRATIONS

rows = {r.id: r for r in registered_rows()}
hit = [r.id for r in rows.values() if r.key.kind == "longitudinal" and r.targets is not None
       and "derived" in r.kinds and "in_sample" in str(r.key.splitting)]
print("in-sample longitudinal rows with declared targets and the derived kind:", len(hit), hit)
for rid in ("G01", "G11.nodes4"):
    r = rows[rid]
    s0 = Support("supported", f"Row {rid} covers this configuration. {RATE_CONDITION_SENTENCE}",
                 r.evidence, row=rid, limits=r.limits)
    checked = qualify_target(s0, None, "wald")
    print(rid, "kinds", sorted(r.kinds))
    print("  derived from checked records :", combine_support([checked] * 2, "derived").label)
    print("  derived from before_width    :", combine_support([s0] * 2, "derived").label)
    t = "The fit truncates at 0.2."
    print("  replay past the bound        :", replay_support(s0, t).label,
          "| restarted from before_width:", s0.label)
print("percentile restricted calibrations:", [k for k in RESTRICTED_CALIBRATIONS if k[1] == "percentile"])

r = rows["G01"]
c = Classification(key=r.key, row=r)
option = r.band_options[0]
print("G01 measured bands:", len(r.measured_bands))
for text, record in (("checked records", None), ("before_width   ", 1)):
    s0 = Support("supported", f"Row G01 covers this configuration. {RATE_CONDITION_SENTENCE}",
                 r.evidence, row="G01", limits=r.limits)
    member = s0 if record else qualify_target(s0, None, "wald")
    out = band_support(c, "influence_curve", [member] * 3, options=option, draws=100_000, targets=[None] * 3)
    print("  band of three unmeasured members, from", text, ":", out.label)
r = rows["G11.nodes4"]
point = Support("supported", "Row G11.nodes4 covers this configuration.", r.evidence, row=r.id, limits=r.limits)
print("derived of two withheld (point) records:", combine_support([point] * 2, "derived").label)
