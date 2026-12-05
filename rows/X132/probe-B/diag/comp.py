"""Competing member on the law's true competing factor vs the learned one (development)."""
import sys, json, warnings
from unittest import mock
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
STREAM = "x132-diag-competing"

def one(rep):
    warnings.simplefilter("ignore")
    from tests.studies import inverse_weight_calibration_longitudinal as S
    from tests.studies import _inverse_weight_longitudinal_laws as laws
    from cleverly.validation import _weight_longitudinal as wl
    g = S.GROUPS["F-LB5c"]
    drawn = S.draw(g, rep, STREAM)
    frame = drawn[0]
    try:
        res = S.fit(g, drawn, S.fit_seed(STREAM, g.name, rep))
    except Exception as e:
        return {'error': repr(e)[:200], 'rep': rep}
    def true_comp(self, time):
        l = frame[f"L{time}"].to_numpy(float); a = frame[f"A{time}"].to_numpy(float)
        s = 1.0 - laws.competing_score(np.nan_to_num(l), np.nan_to_num(a))
        return np.asarray(s, dtype=float)
    out = {}
    for label, patch in (("learned", None), ("true", true_comp)):
        ctx = mock.patch.object(wl._Scores, "competing", true_comp) if patch else mock.patch.object(wl, "__name__", wl.__name__)
        with ctx:
            r = wl.longitudinal_members(res, slopes=0, seed=S.fit_seed(STREAM, "redraw", rep))
        out[label] = {t.name: float(t.p_value) for t in r.tests if t.name.startswith("competing")}
    return out

if __name__ == "__main__":
    reps = int(sys.argv[1])
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(one, range(reps)))
    bad = [r for r in res if 'error' in r]; print('errors', len(bad), bad[:3]); res = [r for r in res if 'error' not in r]
    json.dump(res, open(sys.argv[2], "w"))
    for label in ("learned", "true"):
        for name in sorted(res[0][label]):
            ps = [r[label][name] for r in res]
            print(label, name, "p<.05", sum(p < .05 for p in ps), "/", len(ps))
