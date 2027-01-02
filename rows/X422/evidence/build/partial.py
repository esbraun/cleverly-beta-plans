"""Reproduce the 14 completed checks preceding the study harness exclusion."""
from pathlib import Path
import pytest

nodes = [line.split()[0] for line in Path(__file__).with_suffix(".txt").read_text().splitlines()
         if line.startswith("tests/unit/") and " PASSED " in line]
assert nodes
raise SystemExit(pytest.main(["-q", *nodes]))
