"""Run the guard unchanged and print its two operands."""

from pathlib import Path
from unittest.mock import patch
import tracemalloc

import cleverly
from tests.unit import test_longitudinal_memory_guard as guard

assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
read = tracemalloc.get_traced_memory
predict = guard._memory_guard.predict


def measured():
    current, peak = read()
    print("traced peak (bytes)", peak)
    return current, peak


def forecast(*args, **kwargs):
    result = predict(*args, **kwargs)
    print("forecast (bytes)", result.predicted)
    return result


with (
    patch.object(tracemalloc, "get_traced_memory", measured),
    patch.object(guard._memory_guard, "predict", forecast),
):
    guard.test_the_prediction_holds_the_rows_that_show_a_working_model_its_outcome()
print("guard passed")
