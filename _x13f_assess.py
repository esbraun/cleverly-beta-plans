import sys, warnings, io, pickle
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
from tests.unit.test_event_free_node import _data, _estimator
from cleverly import load
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    result = _estimator(n_folds=1).fit(_data())
    report = result.assess()
    print(type(report).__name__)
    print(str(report)[:1500])
    caps = [c for c in result.assessment_capabilities()] if hasattr(result, "assessment_capabilities") else []
    print(len(caps))
    from cleverly.estimators.serialize import dumps, loads
    again = loads(dumps(result))
    print(again["risk_regimen[control @ t=1]"].inference)
    print(result.diagnostics.score_equations().passed if hasattr(result.diagnostics.score_equations(), "passed") else "score ok")
    print(result.diagnostics.nuisance_models().to_frame().shape)
