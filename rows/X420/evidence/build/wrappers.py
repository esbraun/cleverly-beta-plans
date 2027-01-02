from tests.unit import (
    test_atmle_workflow as atm,
)
from tests.unit import (
    test_blip_projection_record as blip,
)
from tests.unit import (
    test_continuous_survival_early_interval as surv,
)
from tests.unit import (
    test_mediation_result as med,
)

from routes import Transform, l, show

f = med._result()
show(
    "mediation",
    f.contrast(lambda p: float(p[0] - p[1]), ("ey_med[a=1,m=0]", "ey_med[a=0,m=0]")),
)
show("mediation ratio", f.ratio("ey_med[a=1,m=1]", "ey_med[a=0,m=0]"))
f = atm._fit(atm._frame())
show(
    "trial",
    f.contrast(lambda p: 0.5 + 0.01 * p[0], ["ate"], transform=Transform.logit()),
)
f = blip._fit(n_folds=5)
show(
    "blip",
    f.contrast(lambda p: 0.5 + 0.01 * p[0], list(f)[:1], transform=Transform.log()),
)
f = surv._fits(0, 300)[0]
risk = surv._risks(f)[0]
show("survival", f.contrast(lambda x: x[0], [risk.name], transform=Transform.logit()))
g = l._study_result(3)
print("study", sorted(g.estimates))
show(
    "study contrast",
    g.contrast(
        lambda p: 0.5 + 0.01 * p[0],
        sorted(g.estimates)[:1],
        transform=Transform.logit(),
    ),
)
print("complete")
