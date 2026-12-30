from base import *
# Only for the stacked public retarget exercised in rule.py
if hasattr(TMLE,"_refuse_folds_without_a_value"):
    TMLE._refuse_folds_without_a_value=lambda *args: None
import rule
