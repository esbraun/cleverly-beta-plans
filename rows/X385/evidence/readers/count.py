"""Run from the library checkout, passing pytest options and the study test files.
Count unique sample/fit combinations across retries. Diagnostic probe only.
"""

from collections import Counter
from functools import wraps
from hashlib import sha256
from importlib import import_module
from inspect import signature
from pathlib import Path
import os
import sys

import cleverly
import pandas as pd
import pytest
from cleverly.inference.influence import ParameterEstimate

assert Path(cleverly.__file__).is_relative_to(Path.cwd() / "src")
flags = {"constant_node_plugin", "constant_arm_cell_plugin"}
draws = {}
original = ParameterEstimate.std_error


def diagnostic(estimate):
    if estimate.inference in flags:
        return estimate.plugin_std_error
    return original.__get__(estimate)


def watch(module, name):
    function = getattr(module, name)

    @wraps(function)
    def observe(*args, **kw):
        result = function(*args, **kw)
        params = signature(function).bind(*args, **kw)
        params.apply_defaults()
        frame = params.arguments.pop("frame")
        sample = sha256(pd.util.hash_pandas_object(frame).values.tobytes()).hexdigest()[:16]
        choices = []
        for k, v in params.arguments.items():
            if k == "learner":
                v = type(v).__name__
            if k == "cell":
                v = v.name
            choices.append(str(v))
        label = module.__name__.split(".")[-1] + "." + name
        if not os.environ.get("PROBE"):
            owner = os.environ["PYTEST_CURRENT_TEST"].split("::")[0].split("/")[-1]
            if "ovb_limits" in owner and "ovb" not in label:
                return result
        if "ovb" in label:
            scenario = params.arguments["scenario"]
            estimates = {
                p.label: module.result_of(result, scenario, p)[p.name]
                for p in module.PARAMETERS[scenario]
            }
        elif "thin" in label:
            estimates = {str(h): result.estimates[module.level_name(h)] for h in module.HORIZONS}
        else:
            estimates = result.estimates
        held = tuple(
            (key, e.inference, float(e.plugin_std_error))
            for key, e in estimates.items()
            if e.inference in flags
        )
        key = label, sample, tuple(choices)
        draws[key] = held
        return result

    setattr(module, name, observe)


def pytest_collection_finish(session):
    # Only let status-blocked SE guards continue, for counting later fits.
    if os.environ.get("PROBE"):
        ParameterEstimate.std_error = property(diagnostic)
    for stem in (
        "_learned_rule_in_sample_law",
        "_learned_rule_optimal_law",
        "_learned_rule_strata_law",
        "_learned_rule_ovb_limits_law",
        "canonical_sdr_repeated",
        "sdr_repeated_properties",
        "thin_node_supplement",
    ):
        module = import_module("tests.studies." + stem)
        watch(module, "fit_cleverly" if stem.startswith("canonical") else "fit")
        if stem == "sdr_repeated_properties":
            watch(module, "absorbing_fit")
            watch(module, "history_free_fit")
            if not os.environ.get("PROBE"):
                module.fit_cleverly = import_module(
                    "tests.studies.canonical_sdr_repeated"
                ).fit_cleverly


def pytest_sessionfinish(session):
    total, held = Counter(), Counter()
    out = []
    for (label, sample, choices), values in sorted(draws.items()):
        total[label] += 1
        if values:
            held[label] += 1
            out.append(f"{label} {sample} {choices} {values}")
    for label, n in sorted(total.items()):
        out.append(f"{label} {held[label]}/{n}")
    Path(__file__).with_name(os.environ["COUNTS"]).write_text("\n".join(out) + "\n", newline="\n")


if __name__ == "__main__":
    sys.exit(pytest.main(sys.argv[1:], plugins=[sys.modules[__name__]]))
