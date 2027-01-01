from unittest.mock import patch
from repro import fit, missingness_tilt
from cleverly.inference import _hidden


original = _hidden.observed_variance


def exact(*args, **kw):
    linear, full = original(*args, **kw)
    assert full >= linear
    return full, full


def trial(f, grid):
    with patch.object(_hidden, "observed_variance", exact), patch.object(
        _hidden, "withhold_tilt", return_value=False
    ):
        return missingness_tilt(f, grid).to_frame()


if __name__ == "__main__":
    print(trial(fit(), [-1., 0., 2.]).to_string(index=False))
