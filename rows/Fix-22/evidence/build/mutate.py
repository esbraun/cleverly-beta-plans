"""Disable the minimum-size guard in memory and run the regression."""

import pytest

from cleverly.longitudinal import frequency

frequency.MIN_OBSERVATIONS = 1
raise SystemExit(
    pytest.main(["-q", "tests/unit/test_bootstrap_fast_path.py", "-k", "eight_distinct"])
)
