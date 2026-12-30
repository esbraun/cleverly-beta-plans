"""Run one review fault in memory. From tmle, supply the fault and a fresh run id."""

import ast
import importlib.machinery as loaders
from pathlib import Path
import sys
import pytest

name, run = sys.argv[1:]
review = Path(__file__).resolve().parents[2] / "evidence-review/build/mutants.py"
assign = next(
    n
    for n in ast.parse(review.read_text()).body
    if isinstance(n, ast.Assign) and n.targets[0].id == "M"
)
faults = {
    key.value: tuple(
        ast.literal_eval(v) if i else "src/cleverly/" + v.right.value
        for i, v in enumerate(value.elts)
    )
    for key, value in zip(assign.value.keys, assign.value.values)
}
tests = dict(
    score_any="joint_regime_kept",
    score_never="withheld_att_dropped",
    score_corr="corrections_by_arm",
    score_cells_level="score_fixed_level",
    msm_reads="regimen_indicators",
    trial_refit="trial_refit_status",
    inherit="cost_range",
)
file, old, new = faults[name]
path = Path(file).resolve()
original = path.read_bytes()
source = path.read_text(encoding="utf-8")
assert source.count(old) == 1
get_code = loaders.SourceFileLoader.get_code
applied = []


def mutated(loader, module):
    if Path(loader.path).resolve() == path:
        applied.append(module)
        return compile(source.replace(old, new), loader.path, "exec")
    return get_code(loader, module)


loaders.SourceFileLoader.get_code = mutated
try:
    import cleverly

    print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()), name, flush=True)
    temp = Path.cwd().parent / "tmp" / f"fault-{run}-{name}"
    result = pytest.main(
        [
            "-q",
            "--tb=short",
            "--disable-warnings",
            "-p",
            "no:cacheprovider",
            "--basetemp",
            str(temp),
            "tests/unit/test_constant_arm_any_outcome.py::test_" + tests[name],
        ]
    )
finally:
    loaders.SourceFileLoader.get_code = get_code
    assert path.read_bytes() == original
print("applied", applied, "restored", file)
assert applied and result == pytest.ExitCode.TESTS_FAILED
