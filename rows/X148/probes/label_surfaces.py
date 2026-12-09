"""Label surfaces of reading-output.md 'Where the label appears', every family."""
import sys, warnings, json
sys.path.insert(0, "/home/user/cleverly-tmle")
import matplotlib; matplotlib.use("Agg")
from tests.unit.test_plotting_result_matrix import FAMILIES
for name, fit in FAMILIES.items():
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore"); r = fit()
        ests = getattr(r, "estimates", None)
        if ests is None: print(name, "no estimates"); continue
        bad = []
        fr = r.to_frame()
        cols = set(fr.columns)
        for k, e in ests.items():
            sup = getattr(e, "support", None)
            if sup is None: bad.append(f"{k}: no support"); continue
            rp = repr(e); d = e.to_dict()
            exp = sup.label == "experimental"
            if exp != ("[experimental]" in rp): bad.append(f"{k}: repr marker mismatch ({sup.label}) {rp[:80]}")
            if d.get("support") != sup.label: bad.append(f"{k}: to_dict support {d.get('support')} vs {sup.label}")
            if exp and not ("support_reason" in d and "support_evidence" in d): bad.append(f"{k}: experimental to_dict lacks reason/evidence keys {sorted(d)}")
            if sup.limits and "support_limits" not in d: bad.append(f"{k}: limits but no support_limits")
            if exp and not sup.reason: bad.append(f"{k}: experimental without reason")
        if "support" not in cols: bad.append("to_frame lacks support")
        print(name, "OK" if not bad else json.dumps(bad[:4])[:700], flush=True)
    except Exception as ex:
        print(name, "ERROR", type(ex).__name__, str(ex)[:150])
