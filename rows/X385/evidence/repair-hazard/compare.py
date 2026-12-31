from pathlib import Path
import cleverly
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd() / "src").as_posix())
from tests.unit import test_hazard_empty_cells as empty, test_hazard_full_cells as full
from tests.unit import test_hazard_multinode as multi

def record(label, result):
    assert (result.data.weights > 0).all()
    for name, e in result.estimates.items():
        print(label, name, e.psi, e.plugin_std_error, e.inference)

for method in ("one_step", "iterative"):
    record("empty."+method, empty._fit(method))
    record("full."+method, full._fit(method))
for labels in multi.SETS:
    record(".".join(labels), multi.fit(multi.LAW, labels))
