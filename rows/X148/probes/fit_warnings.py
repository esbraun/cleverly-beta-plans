"""Warnings shown during a fit against fit_warnings and the summary, every family."""
import sys, warnings, json
sys.path.insert(0, "/home/user/cleverly-tmle")
import matplotlib; matplotlib.use("Agg")
from tests.unit.test_plotting_result_matrix import FAMILIES
for name, fit in FAMILIES.items():
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            r = fit()
        shown = []
        for x in w:
            if "/src/cleverly/" in (x.filename or "") or x.category.__module__.startswith("cleverly"):
                shown.append((x.category.__name__, str(x.message)))
        # the fixture may fit through test helpers; keep the package's own
        uniq = list(dict.fromkeys(shown))
        recs = getattr(r, "fit_warnings", None)
        rec_msgs = {fw.message for fw in recs} if recs else set()
        missing = [c + ": " + m[:90] for c, m in uniq if m not in rec_msgs]
        s = str(r.summary())
        flat = " ".join(s.split())
        notprinted = [fw.category + ": " + fw.message[:60] for fw in (recs or ()) if " ".join(fw.message.split())[:50] not in flat]
        print(name, type(r).__name__, "has_attr" if recs is not None else "NO fit_warnings", "shown", len(uniq), "unrecorded", len(missing), json.dumps(missing[:3]), "not-in-summary", len(notprinted), json.dumps(notprinted[:2]), flush=True)
    except Exception as ex:
        print(name, "ERROR", type(ex).__name__, str(ex)[:150])
