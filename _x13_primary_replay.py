"""replay_committed over the longitudinal studies, counting the hazard-zero reading's triggers."""

from __future__ import annotations

import sys
import warnings

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from cleverly.estimators import _nuisance  # noqa: E402
from cleverly.longitudinal import msm as msm_module  # noqa: E402
from cleverly.longitudinal import sequential  # noqa: E402
from tests.canonical import replay_committed  # noqa: E402

TRIGGERS = {"constant_target": 0, "constant_fold": 0}
_real = sequential.constant_target


def counting(target, fitted_on):  # type: ignore[no-untyped-def]
    value = _real(target, fitted_on)
    if value is not None:
        TRIGGERS["constant_target"] += 1
    return value


sequential.constant_target = counting
msm_module.constant_target = counting
_RealConstant = _nuisance._ConstantFit


class CountingConstant(_RealConstant):  # type: ignore[misc,valid-type]
    def __init__(self, value: float) -> None:
        TRIGGERS["constant_fold"] += 1
        super().__init__(value)


_nuisance._ConstantFit = CountingConstant

worst = 0.0
for slug in sys.argv[1:]:
    before = dict(TRIGGERS)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            gap = replay_committed.replay([slug], 5, 1, replay_committed.POLICY_LABELS)
        except Exception as error:  # noqa: BLE001
            print(f"{slug}: replay raised {type(error).__name__}: {error}", flush=True)
            continue
    worst = max(worst, gap)
    fired = {k: TRIGGERS[k] - before[k] for k in TRIGGERS}
    print(f"  {slug} triggers {fired}", flush=True)
print(f"worst over all: {worst!r}; triggers total {TRIGGERS}", flush=True)
