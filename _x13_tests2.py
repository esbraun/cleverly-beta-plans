from pathlib import Path

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

p = ROOT / "tests/unit/test_time_to_event_input.py"
s = p.read_text(encoding="utf-8")
old = '''def test_r10_a_container_from_the_other_path() -> None:
    wide = LongitudinalData.from_frame(LAW.frame(), **LAW.fit_columns())
    design = TimeToEvent(time="time", event="event", treatment="A", baseline=["W"])
    with pytest.raises(DataError, match="was built with"):
        CausalStudy(wide, design=design)
'''
new = '''def test_r10_a_container_from_the_other_path() -> None:
    wide = LongitudinalData.from_frame(LAW.frame(), **LAW.fit_columns())
    design = TimeToEvent(time="time", event="event", treatment="A", baseline=["W"])
    with pytest.raises(DataError, match="was built with"):
        CausalStudy(wide, design=design)


def test_r10_a_container_built_with_another_grid_cause_map_or_dose() -> None:
    """A long container is reconciled with the design on its grid, causes and dose kind."""
    roles: dict[str, Any] = {"time": "time", "event": "event", "treatment": "A", "baseline": ["W"]}
    # The default grid of these times is 1 to 3; the container was built on 1 to 4.
    on_four = _build(_frame(), grid=[1, 2, 3, 4])
    with pytest.raises(DataError, match="the default grid"):
        CausalStudy(on_four, design=TimeToEvent(**roles))
    CausalStudy(on_four, design=TimeToEvent(**roles, grid=[1, 2, 3, 4]))
    CausalStudy(_build(_frame()), design=TimeToEvent(**roles))

    events = [1, 0, 2, 1, 0, 2, 0, 1, 2, 0] * 2
    unnamed = _build(_frame(event=events))
    named = {1: "relapse", 2: "death"}
    with pytest.raises(DataError, match="causes="):
        CausalStudy(unnamed, design=TimeToEvent(**roles, causes=named))
    with pytest.raises(DataError, match="causes="):
        CausalStudy(_build(_frame(event=events), causes=named), design=TimeToEvent(**roles))
    CausalStudy(unnamed, design=TimeToEvent(**roles))

    with pytest.raises(DataError, match="continuous_treatment"):
        CausalStudy(_build(_frame()), design=TimeToEvent(**roles, continuous_treatment=True))


def test_a_continuous_dose_on_the_long_path_equals_the_wide_held_fit() -> None:
    """``continuous_treatment=True`` holds a dose over the grid, as ``treatment="D"`` does."""

    def dose(frame: pd.DataFrame) -> pd.Series:
        return frame["A"] + 0.3 + 0.2 * frame["W"]

    learners = {
        "outcome_learner": LogisticRegression(max_iter=1000),
        "pseudo_learner": LinearRegression(),
        "treatment_learner": LogisticRegression(max_iter=1000),
        "censoring_learner": LogisticRegression(max_iter=1000),
    }
    regimens = {"up": Shift(0.5, cap=None)}
    long_frame = LAW.long_frame((1.0, 2.0, 3.0)).assign(D=dose)
    data = LongitudinalData.from_time_to_event(
        long_frame,
        time="time",
        event="event",
        treatment="D",
        baseline=["W"],
        continuous_treatment=True,
    )
    assert data.is_continuous_node(1)
    assert data.treatment_held
    long: Any = LTMLE(regimens, n_folds=1, **learners).fit(data)
    columns = {**LAW.fit_columns(), "treatment": "D", "continuous_treatment": ["D"]}
    wide: Any = LTMLE(regimens, n_folds=1, **learners).fit(LAW.frame().assign(D=dose), **columns)
    assert sorted(long.mechanism.densities) == [1]
    for name in wide.estimates:
        _same(long[name].psi, wide[name].psi)
'''
assert s.count(old) == 1
s = s.replace(old, new)
s = s.replace(
    "import os\n\nimport numpy as np",
    "import os\nfrom typing import Any\n\nimport numpy as np",
)
s = s.replace(
    "import pytest\n\nfrom cleverly import CausalStudy",
    "import pytest\nfrom sklearn.linear_model import LinearRegression, LogisticRegression\n\nfrom cleverly import CausalStudy",
)
s = s.replace(
    "from cleverly.exceptions import DataError\n",
    "from cleverly.exceptions import DataError\nfrom cleverly.interventions import Shift\n",
    1,
)
p.write_bytes(s.encode("utf-8"))

p = ROOT / "tests/unit/test_point_policy_mtp.py"
s = p.read_text(encoding="utf-8")
s += '''

class _FirstCopy:
    """Fit on the first of each set of identical columns, as R's ``glm`` drops aliases.

    A copied-column design repeats the dose in every treatment column, so a penalized fit
    spreads its coefficient over the copies and predicts differently from the held design.
    Dropping the copies makes the two designs one regression.
    """

    def __init__(self, base: Any) -> None:
        self.base = base

    def get_params(self, deep: bool = True) -> dict[str, Any]:
        return {"base": self.base}

    def set_params(self, **params: Any) -> _FirstCopy:
        self.base = params.get("base", self.base)
        return self

    def fit(self, X: Any, y: Any, sample_weight: Any = None) -> _FirstCopy:
        X = np.asarray(X, dtype=float)
        _, first = np.unique(X, axis=1, return_index=True)
        self.keep_ = np.sort(first)
        self.model_ = clone(self.base).fit(X[:, self.keep_], y, sample_weight=sample_weight)
        if hasattr(self.model_, "classes_"):
            self.classes_ = self.model_.classes_
        return self

    def predict(self, X: Any) -> Any:
        return self.model_.predict(np.asarray(X, dtype=float)[:, self.keep_])

    def predict_proba(self, X: Any) -> Any:
        return self.model_.predict_proba(np.asarray(X, dtype=float)[:, self.keep_])


def _dose_panel(n: int = 500, seed: int = 3) -> pd.DataFrame:
    """A three-node survival panel with a continuous baseline dose ``D``, copied as D1..D3."""
    rng = np.random.default_rng(seed)
    w = rng.integers(0, 2, n).astype(float)
    d = rng.uniform(0.0, 2.0, n) + 0.5 * w
    frame: dict[str, Any] = {"W": w, "D": d}
    alive = np.ones(n, dtype=bool)
    for k in (1, 2, 3):
        frame[f"D{k}"] = np.where(alive, d, np.nan)
        stay = np.where(alive, rng.binomial(1, 0.92, n).astype(float), np.nan)
        frame[f"C{k}"] = stay
        event = rng.binomial(1, 1.0 / (1.0 + np.exp(2.0 - 0.6 * d + 0.4 * w)), n)
        frame[f"Y{k}"] = np.where(alive & (stay == 1.0), event.astype(float), np.nan)
        alive = alive & (stay == 1.0) & (event == 0)
    return pd.DataFrame(frame)


def test_a_continuous_shift_at_node_one_equals_identity_shifts_on_copied_columns() -> None:
    """The held dose fits one density, at node 1, and equals the copied-column plan.

    ``Shift(0)`` at a copied node has the ratio ``g(a) / g(a)``, exactly one, so the two
    fits agree once the copied columns enter each regression once.
    """
    settings: dict[str, Any] = {
        "n_folds": 1,
        "outcome_learner": _FirstCopy(LogisticRegression(max_iter=1000)),
        "pseudo_learner": _FirstCopy(LinearRegression()),
        "treatment_learner": LogisticRegression(max_iter=1000),
        "censoring_learner": _FirstCopy(LogisticRegression(max_iter=1000)),
        "simultaneous": False,
    }
    columns = {"baseline": ["W"], "censoring": ["C1", "C2", "C3"], "outcome": ["Y1", "Y2", "Y3"]}
    frame = _dose_panel()
    up = Shift(0.5, cap=None)
    held = LTMLE({"up": up}, **settings).fit(
        frame, treatment="D", continuous_treatment=["D"], **columns
    )
    copied = LTMLE({"up": DynamicRegimen("up", (up, NATURAL, NATURAL))}, **settings).fit(
        frame, treatment=["D1", "D2", "D3"], continuous_treatment=["D1", "D2", "D3"], **columns
    )
    assert sorted(held.mechanism.densities) == [1]
    assert sorted(copied.mechanism.densities) == [1, 2, 3]
    for name in held.estimates:
        assert held[name].psi == pytest.approx(copied[name].psi, rel=1e-12, abs=1e-12)
        np.testing.assert_allclose(
            held[name].influence_curve, copied[name].influence_curve, rtol=1e-10, atol=1e-12
        )
    # The shift moves the risk, so the identity is not one between two natural courses.
    natural = LTMLE({"natural": NATURAL}, **settings).fit(
        frame, treatment="D", continuous_treatment=["D"], **columns
    )
    moved = held.psi("risk_regimen[up @ t=3]") - natural.psi("risk_regimen[natural @ t=3]")
    assert abs(moved) > 0.01
'''
s = s.replace(
    "import numpy as np\nimport pytest\n",
    "import numpy as np\nimport pandas as pd\nimport pytest\nfrom sklearn.base import clone\nfrom sklearn.linear_model import LinearRegression, LogisticRegression\n",
    1,
)
p.write_bytes(s.encode("utf-8"))
