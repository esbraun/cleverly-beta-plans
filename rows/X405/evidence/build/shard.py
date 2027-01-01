"""Select a deterministic registration shard for the runner smoke."""
import sys
import pytest
from tests.studies.evidence.registry import registered
i,total=map(int,sys.argv[1:])
assert 0<=i<total
slugs=[r.slug for r in registered() if r.slug!="deep-ltmle-stack"]
raise SystemExit(pytest.main(["-q","--durations=0",*[
    f"tests/unit/test_property_runner_smoke.py::test_property_worker[{s}]"
    for s in slugs[i::total]]]))
