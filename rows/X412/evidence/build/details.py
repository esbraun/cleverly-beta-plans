"""Read back the binomial comparison and exercise the cost warning with a clock stub."""

from pathlib import Path
from unittest.mock import patch
import warnings

import cleverly
from cleverly.exceptions import CostWarning
from tests.unit import test_interval_check as tests
from cleverly.validation import interval_check as ic

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.simplefilter("ignore")
fit = tests.grid.__wrapped__()
check = fit.check_interval(n_draws=96, random_state=3127)
q = 931 / 1882
upper = ic.beta_quantile(0.975, 856, 227)
for row, risk in zip(check.rows, (q, (q + upper) / 2, upper), strict=True):
    exact = tests._exact(risk)
    error = (exact * (1 - exact) / row.shown) ** 0.5
    print(
        row.population,
        row.covered,
        row.shown,
        f"{exact:.6f}",
        f"{(row.coverage - exact) / error:+.2f}",
    )
with warnings.catch_warnings(record=True) as records:
    warnings.simplefilter("always", CostWarning)
    with patch.object(ic, "perf_counter", side_effect=[0.0, 301.0]):
        fit.check_interval(n_draws=1, random_state=3127)
    costs = [r.message for r in records if issubclass(r.category, CostWarning)]
    assert len(costs) == 1
    print(costs[0])
