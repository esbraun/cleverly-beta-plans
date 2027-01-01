from tests.studies.evidence.registry import registered
from pathlib import Path
rows=registered()
print(len(rows),"registered records")
fixture=Path("tmle/tests/canonical/option_fixtures/parity.py").read_text()
for line in fixture.splitlines():
    if "return y, fit, mean_submodel(" in line or 'iterate="best"' in line:
        print(line.strip())
print("Study counts and configuration audit from plan section 5 at identical BASE.")
