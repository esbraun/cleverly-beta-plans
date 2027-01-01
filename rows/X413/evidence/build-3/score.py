"""From tmle, compare the status reasons with the available score readings."""
from pathlib import Path
import warnings
import cleverly
from tests.unit.test_score_assessment_tmle import TIGHT_BOUNDS, six_assess

print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()).as_posix())
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    for bounds in (None, TIGHT_BOUNDS):
        report = six_assess("log_ratio", g_bounds=bounds)
        item = next(iter(report.estimates.values()))
        print(bounds, item.support.reason)
        print([(m.code, m.where) for m in item.cautions])

