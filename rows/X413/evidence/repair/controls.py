from unittest.mock import patch
from tests.studies import caution_counts as study
print({k:len(v) for k,v in study.KINDS.items()})
def rows(missing):
    data={}
    for law in study.LAWS:
        keys=study.targets(law)
        one=keys[1] if law in study.CLUSTERS else keys[0]
        estimates={k:dict(fire=False,unread=False,marks=[],covered=not(law in study.OFF and law!=missing and k==one)) for k in keys}
        data[law]=[dict(estimates=estimates)]*study.GOAL
    return data
with patch.object(study,'truths',study.targets):
    for missing in [None,*sorted(study.OFF)]:
        try:
            study.report(rows(missing))
            print('accepted',missing)
        except RuntimeError as error:
            print('rejected',missing,error)
