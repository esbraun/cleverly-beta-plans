"""Patch one live function for one witness. Restore it even on failure."""
import inspect, pathlib, pytest, warnings
import cleverly
from tests.unit import test_log_ratio_inference as t
from cleverly.estimators.tmle import TMLE
assert pathlib.Path(cleverly.__file__).is_relative_to(pathlib.Path.cwd())
warnings.simplefilter("ignore")
def run(label,owner,name,old,new,case="raw"):
    original=getattr(owner,name)
    source=inspect.getsource(original)
    assert source.count(old)==1,(label,source.count(old))
    ns={}
    exec("from __future__ import annotations\nif True:\n"+__import__("textwrap").indent(source.replace(old,new),"    "),original.__globals__,ns)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(owner,name,ns[name])
        matrices=t.matrices.__wrapped__(patch)
        try:
            if case=="fold":t.test_slice_divisors("fold",6,patch,matrices)
            elif case in ("A","P"):t.test_joint_maps(case=="P",False,patch,matrices)
            else:t.test_raw_moment(case=="third",patch,matrices)
        except AssertionError as err:
            print(label,"FAIL as expected",str(err).strip()[:90].replace("\n"," "))
        else:raise RuntimeError(label)
    assert getattr(owner,name) is original
def p(label,old,new,case="raw"):
    run(label,t.tb,"effect_modification_coefficients",old,new,case)
for arm in ("t","r"):
    p("sign "+arm,"residual * ratio_inverse",f"residual * ratio_inverse * np.where(treatment==model.arms[{arm}],-1,1)")
    p("drop "+arm,"predictions[:, t] + predictions[:, r] + residual",f"predictions[:, {'r' if arm=='t' else 't'}] + residual")
p("divide by e","residual * ratio_inverse","residual * ratio_inverse / e")
p("double weight","phi, e, w, total","phi, e, w*w, total")
p("third arm","residual * ratio_inverse","residual * np.where(treatment==1,2.5,ratio_inverse)","third")
p("LU","dgetrf(np.asarray(jacobian","dgetrf(np.asarray(fit.jacobian")
p("metric","metric=jacobian","metric=fit.jacobian","P")
p("final map","pieces,\n        jacobian,","pieces,\n        fit.jacobian,","P")
p("P local pull","both * e *","total * e *","P")
run("A local pull",t.ec,"score_assessment","slope=total * e","slope=(d_t+d_r) * e","A")
run("A loading",t.ec,"score_assessment","jacobian=jacobian,","jacobian=phi.T @ ((w*total*e*(1-e))[:,None]*phi)/n,","A")
run("column swap",TMLE,"_retarget_detailed","1 / probabilities[take, column]","1 / probabilities[take, 1-column]")
run("initial regression",TMLE,"_estimates_for","targeted = fluctuation.targeted","targeted = nuisance.outcome")
run("pooled index",TMLE,"_estimates_for","ratio_inverse = ratio_inverse[index]","ratio_inverse = ratio_inverse[:len(index)]","fold")
print("restored")
