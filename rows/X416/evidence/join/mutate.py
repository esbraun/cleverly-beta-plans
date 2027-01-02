"""Replace the shown upper denominator with total deliveries in memory."""

import inspect
import pytest
from tests.studies.evidence import inference

src = inspect.getsource(inference.binary_pairs)
assert src.count('"shown_upper": conditional') == 1
exec(
    src.replace('"shown_upper": conditional', '"shown_upper": (hits, total) if shown else None'),
    vars(inference),
)
raise SystemExit(
    pytest.main(
        [
            "-q",
            "--tb=no",
            "tests/unit/test_study_reading.py::test_withheld",
            "tests/unit/test_learned_rule_optimal_regret_design.py::test_withheld_endpoints",
        ]
    )
)
