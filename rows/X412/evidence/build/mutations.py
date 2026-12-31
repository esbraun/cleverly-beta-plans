"""Run from the library root. Each change lives only in this process."""

import inspect
import warnings
from pathlib import Path
from time import perf_counter

import cleverly
import pytest
from tests.unit import test_interval_check as tests
from tests.studies.fold_floor import few_folds_allowed
from tests.unit.summary_fixtures import interval as fixtures
from cleverly.validation import interval_check as ic

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.simplefilter("ignore")
source = inspect.getsource(ic)
grid = tests.grid.__wrapped__()


def check_display(name):
    check = fixtures.FIXTURES[name]()
    fixtures._numbers(check, str(check.summary()))


cases = [
    ("11 misprint truth", "display", ("comparison",), "{self.truth:.3f}", "{self.truth+1:.3f}"),
    (
        "11 hide missing draws",
        "display",
        ("omitted",),
        "include_all = any(row.shown < row.requested for row in self.rows)",
        "include_all = False",
    ),
    ("1 equal ATT weights", "truth", (2,), "code = target.population_code()", "code = None"),
    (
        "1 reverse comparison",
        "truth",
        (3,),
        "value, reference = _contrast_codes",
        "reference, value = _contrast_codes",
    ),
    (
        "1 ignore move",
        "move",
        (grid,),
        "_truth(target, moved, weights)",
        "_truth(target, m, weights)",
    ),
    (
        "2 clip before drawing",
        "draws",
        (grid,),
        "np.cumsum(g[rows, :-1]",
        "np.cumsum(g[rows, :-1].clip(.1,.9)",
    ),
    (
        "3 lose declaration",
        "design",
        (),
        "known_treatment=sample.known_treatment",
        "known_treatment=None",
    ),
    (
        "3 reverse declaration",
        "design",
        (),
        "known_treatment=sample.known_treatment",
        "known_treatment=replace(sample.known_treatment,values=sample.known_treatment.values[::-1])",
    ),
    (
        "4 skip averaging",
        "copies",
        (),
        "(average(g) if data.known_treatment is None else g), average(m)",
        "g, m",
    ),
    ("5 use plain risk", "move", (grid,), "where=expected > 0", "where=False"),
    ("5 accept empty population", "mass", ("att", 0.2), "if not weights.sum():", "if False:"),
    ("6 drop divisor", "groups", (grid,), "change / np.sqrt(1 + rare)", "change"),
    (
        "6 doubling grid",
        "groups",
        (grid,),
        "best = int(np.argmax(change / np.sqrt(1 + rare)))",
        "best = int(np.argmax(np.where((np.diff(np.r_[0, np.floor(np.log2(expected))]) > 0) | (ends==len(p)-1),change / np.sqrt(1 + rare),0)))",
    ),
    (
        "6 only one arm",
        "groups",
        (grid,),
        "arms = [int(code) for code in target.codes]",
        "arms = [int(code) for code in target.codes[:1]]",
    ),
    (
        "7 reuse fitted truth",
        "exact",
        (grid,),
        "_truth(target, moved, weights)",
        "_truth(target, m, weights)",
    ),
    ("8 drop failures", "counts", None, 'return "failed"', 'return "withheld"'),
    ("8 empty arm withheld", "thin_draws", (), 'return "failed"', 'return "withheld"'),
    ("8 narrow limits", "counts", None, "beta_quantile(0.025,", "beta_quantile(0.05,"),
    (
        "9 change seed",
        "unchanged",
        (),
        "engine = deepcopy(_bandless(result))",
        "result.estimator.random_state=1; engine = deepcopy(_bandless(result))",
    ),
    ("10 refuse unequal weights only", "refusals", None, "data.weights_name is not None", "False"),
    (
        "10 skip preflight",
        "sweep",
        ("reconfigured_stratified",),
        "configuration = result.estimator._refit_configuration_refusal(data)",
        "configuration = None",
    ),
    ("11 verdict", "print", (), 'short_repr("IntervalCheck"', 'short_repr("IntervalCheck passed"'),
    (
        "12 last split",
        "first_split",
        ({"repeats": 3},),
        "data, nuisance = result.data, result.nuisance",
        "data, nuisance = result.data, result.nuisances[-1]",
    ),
]
failed = []
start = perf_counter()
for label, name, args, old, new in cases:
    assert source.count(old) == 1, old
    with pytest.MonkeyPatch.context() as patch, few_folds_allowed():
        if name == "sweep":
            tests.test_sweep(*args)
        try:
            exec(compile(source.replace(old, new), ic.__file__, "exec"), ic.__dict__)
            if name == "first_split":
                tests.test_first_split(*args, patch)
            elif name == "display":
                check_display(*args)
            else:
                getattr(tests, "test_" + name)(*((patch,) if args is None else args))
        except (
            AssertionError,
            AttributeError,
            IndexError,
            ValueError,
            pytest.fail.Exception,
        ) as exc:
            line = exc.__traceback__
            while line.tb_next and "test_interval_check" not in line.tb_frame.f_code.co_filename:
                line = line.tb_next
            print(label, name, type(exc).__name__, line.tb_lineno, flush=True)
        else:
            print("SURVIVED", label, flush=True)
            failed.append(label)
        finally:
            exec(compile(source, ic.__file__, "exec"), ic.__dict__)
print(len(cases) - len(failed), "detected in", round(perf_counter() - start, 2), "s")
assert not failed, failed
