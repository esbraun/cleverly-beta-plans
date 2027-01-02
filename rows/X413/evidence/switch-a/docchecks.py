from doctest import DocTestFinder, DocTestRunner
from cleverly.effect_curves import score_assessment_support
from cleverly.estimators.dose_response import dose_response_support
from cleverly.estimators.mediation import mediation_support
from cleverly.exposure_ranking import exposure_ranking_support
from cleverly.survival.longitudinal_result import continuous_longitudinal_support
from cleverly.survival.result import (
    continuous_bootstrap_support,
    continuous_survival_support,
)

runner = DocTestRunner()
for f in [
    score_assessment_support,
    dose_response_support,
    mediation_support,
    exposure_ranking_support,
    continuous_longitudinal_support,
    continuous_bootstrap_support,
    continuous_survival_support,
]:
    for t in DocTestFinder().find(f):
        runner.run(t)
result = runner.summarize()
print(result)
assert not result.failed
