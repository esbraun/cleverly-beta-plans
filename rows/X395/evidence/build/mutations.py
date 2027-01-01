"""Run from the library root. Change one function in memory and restore it each time."""

from pathlib import Path
from inspect import getsource
from textwrap import dedent
import warnings
import cleverly
from cleverly.inference import influence as inf, delta
from cleverly.targets import builtin
from tests.unit import test_static_rr_interval as cases

assert Path(cleverly.__file__).resolve().is_relative_to(Path("src").resolve())
P = inf.ParameterEstimate


def atom():
    cases.test_atoms(False)


def boundary():
    cases.test_boundary(-1)


def native():
    cases.test_native_and_saved(1)


def kill(label, fn, a, b, test):
    code = dedent(getsource(fn))
    assert a in code, a
    ns = {}
    exec("from __future__ import annotations\n" + code.replace(a, b), fn.__globals__, ns)
    original = fn.__code__
    try:
        fn.__code__ = ns[fn.__name__].__code__
        try:
            test()
        except AssertionError:
            print(label, test.__name__, "failed as required")
        else:
            raise RuntimeError(label)
    finally:
        fn.__code__ = original
    test()


warnings.simplefilter("ignore")
kill(
    "swap",
    inf.ratio_estimates,
    "log_ratio_influence(psi_one, ic_one, psi_zero, ic_zero)",
    "log_ratio_influence(psi_zero, ic_zero, psi_one, ic_one)",
    atom,
)
kill("missing divisor", delta.log_ratio_influence, " / psi_one", "", atom)
kill("reverse sign", delta.skew_widened_ci, "shift = float", "shift = -float", atom)
kill("raw center", P._asymmetric_interval, "float(self.inference_value)", "self.psi", atom)
kill("missing exp", P._rule_limits, "float(np.exp(low)), float(np.exp(high))", "low, high", atom)
kill("symmetric", P._test_value, "or self._skew_reference() is not None", "", native)
kill("inclusive", P._widens_static_rr, "> math.sqrt", ">= math.sqrt", boundary)
kill(
    "signed",
    P._widens_static_rr,
    "abs(float(self.acceleration))",
    "float(self.acceleration)",
    boundary,
)
kill("count only", builtin._ratio_contrasts, "and ctx.cluster is None", "", cases.test_exclusions)
kill(
    "outer draw",
    inf.median_estimates,
    "all(part._static_rr and part.n_clusters == part.n for part in parts)",
    "parts[0].reads_skew_t",
    cases.test_split,
)
kill("double score", P._asymmetric_interval, "margin=margin", "margin=2*margin", cases.test_score)
print("all restored")
