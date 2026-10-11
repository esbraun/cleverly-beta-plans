"""replay_committed over every registered study whose modules use QuasiBinomialGLM.

The separation warning is an error here, so a replayed fit that takes the new branch shows.
"""

from __future__ import annotations

import importlib
import inspect
import sys
import warnings

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from tests.canonical import replay_committed  # noqa: E402
from tests.studies.evidence.registry import registered  # noqa: E402
from tests.studies.fractional_glm import QuasiBinomialSeparationWarning  # noqa: E402

SKIP = {"point-treatment-survival", "point-treatment-survival-crossfit", "point-treatment-survival-policies"}


def uses_glm(record) -> bool:  # type: ignore[no-untyped-def]
    names = [record.runner_module]
    try:
        names.append(record.properties().__name__)
    except Exception:  # noqa: BLE001
        pass
    for name in names:
        module = importlib.import_module(name)
        source = inspect.getsource(module)
        if "QuasiBinomialGLM" in source or "fractional_glm" in source:
            return True
        for value in vars(module).values():
            mod = getattr(value, "__module__", "") or ""
            if mod.startswith("tests.studies") and mod != name:
                try:
                    if "QuasiBinomialGLM" in inspect.getsource(importlib.import_module(mod)):
                        return True
                except Exception:  # noqa: BLE001
                    pass
    return False


slugs = [r.slug for r in registered() if r.slug not in SKIP and uses_glm(r)]
print("studies:", slugs, flush=True)
worst = 0.0
for slug in slugs:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        warnings.simplefilter("error", QuasiBinomialSeparationWarning)
        try:
            gap = replay_committed.replay([slug], 5, 1, replay_committed.POLICY_LABELS)
            worst = max(worst, gap)
        except QuasiBinomialSeparationWarning as error:
            print(f"{slug}: SEPARATION BRANCH TAKEN: {error}", flush=True)
        except Exception as error:  # noqa: BLE001
            print(f"{slug}: replay raised {type(error).__name__}: {error}", flush=True)
print(f"worst over all: {worst!r}", flush=True)
