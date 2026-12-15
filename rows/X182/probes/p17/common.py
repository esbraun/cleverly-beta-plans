import warnings, sys, re, traceback
warnings.simplefilter("ignore")
import numpy as np
from cleverly.exceptions import *

RESULTS = []
def check(label, fn, cls, code, pattern=None):
    """Run fn, expect error of class cls (exact class or subclass) with refusal.reason == code."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fn()
    except Exception as e:
        reason = getattr(getattr(e, "refusal", None), "reason", None)
        clsname = type(e).__name__
        cls_ok = (cls is None) or type(e).__name__ == cls
        code_ok = (code is None) or (str(reason) == code)
        msg_ok = True if pattern is None else bool(re.search(pattern, str(e), re.S))
        verdict = "TIED" if (cls_ok and code_ok and msg_ok) else "MISMATCH"
        print(f"[{verdict}] {label}: raised {clsname} reason={reason} msg_match={msg_ok}\n     msg: {str(e)[:260]!r}")
        return verdict
    print(f"[MISMATCH] {label}: NO EXCEPTION")
    return "NOEXC"
