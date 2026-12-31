from pathlib import Path
import cleverly
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd() / "src").as_posix())
from cleverly.inference.influence import bounded_status
for risk in (0.0, 1.0):
    for prior in ("influence_curve", "constant_node_plugin"):
        status = bounded_status(prior, risk, (0.0, 1.0))
        print(risk, prior, status)
        assert status == ("out_of_range_plugin" if prior == "influence_curve" else prior)
print("PASS")
