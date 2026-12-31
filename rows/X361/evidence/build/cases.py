"""Classify the registered D cases without loading other studies."""
from tests.studies import support_cases as support
from cleverly._support import adaptive_nuisance_shortfall
for case in support._d_cases():
    c=support.classification(case)
    assert c.row is not None and c.row.id==case.row,case.row
    print(case.slug,case.cell,c.row.id,c.label,'adaptive' if any(adaptive_nuisance_shortfall(c,k) for k in c.row.kinds) else 'no adaptive shortfall')

