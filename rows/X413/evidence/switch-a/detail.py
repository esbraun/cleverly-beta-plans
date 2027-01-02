from tests.unit._capability_sweep_support import KINDS
r=KINDS['clustered+adaptive_nuisance'].fit()
report=r.assess(include_redraws=False,random_state=910140)
for group in (report.validation, report.diagnostics, report.sensitivity):
 for item in group.items:
    if 'experimental' in item.detail:print(item.name,item.detail)
