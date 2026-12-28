"""The rule of cleverly-tmle 6ad822cd, beside whichever version is on the path.

``BEFORE`` names its file: ``git show 6ad822cd:src/cleverly/inference/_silent_outcomes.py > before.py``.
"""

import importlib.util
import os
import sys

_SPEC = importlib.util.spec_from_file_location("cleverly.inference._silent_before", os.environ["BEFORE"])
rule = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = rule
_SPEC.loader.exec_module(rule)
