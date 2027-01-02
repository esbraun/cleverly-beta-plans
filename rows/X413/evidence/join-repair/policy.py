"""The numerator of a policy combined with an unresolved odds tilt."""

import traceback
from tests.unit.test_unseen_history_share import (
    TWO_LEVELS,
    table,
    DynamicRegimen,
    HALF,
    Incremental,
)
from cleverly.longitudinal import ParametricGFormula

for rules in ((HALF, Incremental(2.0)), (Incremental(2.0), HALF)):
    try:
        ParametricGFormula({"q": DynamicRegimen("q", rules)}, random_state=173).fit(
            table({**TWO_LEVELS, (0, 1): 100}),
            outcome="Y",
            treatment=["A1", "A2"],
            baseline=["W"],
            time_varying=[[], []],
        )
    except Exception as exc:
        print(type(exc).__name__, str(exc))
        for frame in traceback.extract_tb(exc.__traceback__)[-10:]:
            print(frame.filename.split("/")[-1], frame.lineno, frame.name, frame.line)
