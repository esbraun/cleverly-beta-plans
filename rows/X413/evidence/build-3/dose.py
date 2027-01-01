"""Run from tmle to contrast design and curve degrees of freedom."""
from pathlib import Path
import warnings
import cleverly
from cleverly.estimators.dose_response import _few_rows
from tests.unit.test_dose_response import FIT_CURVE, _fit, _sample

print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()).as_posix())
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    frame = _sample(1500, 0)
    result = _fit(frame, FIT_CURVE)
    for name, item in result.estimates.items():
        print(name, item.support.label, "design", item.design_df, "curve", item.effective_df,
              "old note", _few_rows(item), [(m.code, m.count) for m in item.cautions])
    source = Path("src/cleverly/estimators/dose_response.py").read_text(encoding="utf8")
    for i, line in enumerate(source.splitlines(), 1):
        if "does not yet support clustered rows" in line or "df = estimate.effective_df" in line:
            print(i, line.strip())

