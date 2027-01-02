"""Run related unit checks from the reference search, leaving out study machinery."""
from pathlib import Path
import pytest

files = {}
for row in Path(__file__).with_name("search.txt").read_text().splitlines():
    path, *names = row.split()
    if any(token in path for token in (
        "test_adaptive_iptw", "estimator_invariances", "_sites.py", "documentation_settings",
        "band_rerun", "canonical_regenerate", "method_evidence", "property_loops", "point_ratio_evidence",
        "design_width_studies", "point_only_scenarios",
    )):
        continue
    if path > "tests/unit/test_observed_law_natural_course.py":
        files[path] = set(names)

class Select:
    def pytest_collection_modifyitems(self, items):
        chosen = []
        for item in items:
            path, *parts = item.nodeid.split("::")
            key = parts[-1].split("[")[0]
            if ((key in files[path] and "[" not in parts[-1]) or "iptw" in item.nodeid.lower()
                or (path.endswith("test_documentation_api.py") and key != "test_every_shipped_example_runs")
                or key in ("test_every_documented_example_is_registered",
                           "test_every_python_example_uses_the_executable_house_fence")):
                chosen.append(item)
        items[:] = chosen

raise SystemExit(pytest.main(["-q", "-vv", "--tb=short", *files], plugins=[Select()]))
