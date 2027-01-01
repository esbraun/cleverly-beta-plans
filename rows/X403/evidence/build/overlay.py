"""Compare both fits' width decisions with the replay expectation and current scope."""
from reports import *
from cleverly.longitudinal import estimator
from cleverly._support import with_width
from tests.studies import curve_levels_replay as replay, point_survival_properties as owner
from unittest.mock import patch
calls=[]
label=estimator._FitWidths.label
def observe(widths,es):
    out=label(widths,es)
    calls.append((widths,es,out))
    return out
with patch.object(estimator._FitWidths,"label",observe):
    result=owner.fit_label(replay.LABEL,owner.draw(replay.LABEL,replay.N,740315))
for widths,before,after in calls:
    errors=[]
    for k,e in before.items():
        args=widths.ratios(k),*estimator._shown_kind(e)
        if after[k].support!=with_width(e.support,*args):errors.append(k)
        assert after[k].support==with_width(e.support._ordinary,*args,scope=widths.scope(k))
    print(digest(after),len(errors),"unscoped mismatches")
print(digest(result.repeats[0].estimates))
