"""New withholdings and labels of the rule in the first 400 fits that main shows, cell by cell."""
import sys, warnings, json, time
sys.path.insert(0, "/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
import numpy as np
from joblib import Parallel, delayed
from cleverly.inference._projection_leverage import UNESTIMABLE_SHARE
from cleverly.exceptions import CleverlyError
def read(estimates):
    out = {}
    for name, e in estimates.items():
        share = max((p.silent_share for p in e.deciding), default=0.0)
        other = any(p.design.unestimable_shares(p.coefficients)[0] > UNESTIMABLE_SHARE or p.design.deciding_dfs(p.coefficients)[0] + 1 < 3 for p in e.deciding)
        new = (not e.supplies_inference) and share > .1 and not other and e.inference == "few_deciding_units_plugin"
        out[name] = (bool(e.supplies_inference or new), bool(new), float(share), str(e.inference))
    return out
def one(study, cell, r):
    warnings.simplefilter("ignore")
    try:
        if study == "thin":
            from tests.studies import projection_thin_cells as S; laws = S.laws
            c = S.CELLS[cell]; res = laws.fit(c.law, laws.draw(c.law, S.sample_rng(cell, r, 0))); est = dict(zip(laws.truths(c.law), res.estimates.values(), strict=True))
        elif study == "rep":
            from tests.studies import replicate_thin_projections as S; laws = S.laws
            c = S.CELLS[cell]; res = laws.fit(c.law, laws.draw(c.law, S.sample_rng(cell, r, 0))); est = dict(zip(laws.truths(c.law), res.estimates.values(), strict=True))
        else:
            from tests.studies import score_assessment, score_assessment_compositions
            from tests.studies.evidence.seeds import stream_seed
            S = score_assessment if study == "score" else score_assessment_compositions
            g = S.GROUP_BY_LABEL[cell]; seed = stream_seed(S.STUDY, "property_sample", cell, r); f, _ = S.draw_from_seed(cell, g.n, seed)
            est = S.fit_group(g, f, random_state=seed % 2**31)["estimates"]
        return read(est)
    except CleverlyError as x: return {"err": type(x).__name__}
def run(study, cell, N=400):
    t = time.time(); rows = []; at = 0
    while True:
        rows += Parallel(4)(delayed(CE.one)(study, cell, r) for r in range(at, at + (420 if at == 0 else 60))); at = len(rows)
        ok = [q for q in rows if "err" not in q]; names = list(ok[0])
        if min(sum(q[k][0] for q in ok) for k in names if any(q[k][0] for q in ok)) >= N or at > 3000: break
    out = dict(study=study, cell=cell, fits=at, errors=len(rows) - len(ok), seconds=round(time.time() - t))
    for k in names:
        shown = [q[k] for q in ok if q[k][0]][:N]
        out[k] = [len(shown), sum(q[1] for q in shown), sum(.01 < q[2] <= .1 for q in shown), round(max([q[2] for q in shown], default=0), 4)]
    print(json.dumps(out), flush=True)
if __name__ == "__main__":
    sys.path.insert(0, "/tmp/x343"); import census as CE
    for a in sys.argv[1:]: run(*a.split(":"))
