"""Which clustered fits the marginal sensitivity bounds refuse today, and what they give with the status read as influence_curve.
python marginal.py  (library root, src on the path)"""
import os,sys,warnings
os.environ["OMP_NUM_THREADS"]="1"; sys.path[:0]=["src","."]; warnings.simplefilter("ignore")
from unittest.mock import patch
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import importlib.util,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import floors
import cleverly.sensitivity.marginal as M
for J in (4,6,8,9,10,14,15,20,40):
    R=floors.fit(J)
    fitr=M.marginal_bound_refusal(R)
    for n in ("ate","ey1"):
        e=R.estimates[n]; ref=M.marginal_estimand_refusal(R,n)
        with patch.object(M,"ESTIMAND_FLOOR_STATUSES",frozenset()), patch.object(type(R),"inference_status",lambda self:"influence_curve"):
            ok=M.marginal_bound_refusal(R) is None and M.marginal_estimand_refusal(R,n) is None
            lim=None
            if ok and e.supplies_inference:
                b=M.marginal_sensitivity_bounds(R,gamma=(1.0,1.5),estimand=n) if hasattr(M,"marginal_sensitivity_bounds") else None
                lim=b
        print(J,n,e.inference,[c.code for c in e.cautions if c.code=="few_clusters"],"today","fit refuses" if fitr else "estimate refuses" if ref else "answers","ci",tuple(round(v,4) for v in e.ci) if e.supplies_inference else None, "without that refusal", lim if lim is None else "set interval at 1", None if lim is None else (round(lim.rows[0].lower_limit,4),round(lim.rows[0].upper_limit,4)))
