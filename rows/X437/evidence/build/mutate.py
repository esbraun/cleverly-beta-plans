"""Run from the library root. Each edit lives only for one test invocation."""
import inspect, textwrap, io, contextlib
import pytest
from cleverly.estimators import TMLE, CTMLE
path="tests/unit/test_point_arm_weight.py"
for cls,method,old,new,case in [
 (TMLE,"_check_arm_weights","return discrete_policy_reads(","return False and discrete_policy_reads(","test_policy_destination"),
 (TMLE,"_check_arm_weights","if not data.has_arms","if True or not data.has_arms","test_retarget_arm"),
 (TMLE,"_check_arm_weights","if not data.has_arms","if True or not data.has_arms","test_availability_and_plan"),
 (TMLE,"_preflight_fit_configuration","self._check_arm_weights(data, estimands)","pass","test_arm_without_weight"),
 (TMLE,"_check_arm_weights","data.arm_label(arm)!r","arm","test_requested_arm"),
 (TMLE,"_check_arm_weights","if data.strata is not None:","if False:","test_stratum"),
 (TMLE,"_check_arm_weights","if draw.is_single:","if True:","test_outer_training[0]"),
 (TMLE,"_check_arm_weights","enumerate(folds)","enumerate(folds[:1])","test_outer_training[1]"),
 (CTMLE,"_repeat_draws","folds=(selection,)","folds=(selection,) if False else ()","test_selection_training[False]"),
 (CTMLE,"_repeat_draws","folds=(nested,)","folds=()","test_selection_training[True]"),
 (TMLE,"_check_arm_weights","return bool(np.any(density","return False and bool(np.any(density","test_regime_support"),
 (TMLE,"_check_arm_weights","set(estimands) - {NATURAL_COURSE_TARGET}","set(estimands)","test_unused_arm[ey_obs]"),
 (TMLE,"_check_arm_weights","return f\"ey{int(arm)}\" in stems","return True","test_unused_arm[ey0]"),
 (TMLE,"_check_arm_weights","return bool(np.any(density","return True or bool(np.any(density","test_regime_skips_unused_arm"),
]:
    original=getattr(cls,method)
    src=textwrap.dedent(inspect.getsource(original))
    assert old in src
    env={}
    exec("from __future__ import annotations\n"+src.replace(old,new,1),original.__globals__,env)
    if cls==CTMLE:
        exec("from __future__ import annotations\n"+src.replace(old,new,1).replace("super()","super(CTMLE,self)"),original.__globals__,env)
    try:
        setattr(cls,method,env[method])
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf),contextlib.redirect_stderr(buf):
            rc=pytest.main(["-q","--tb=short",path+"::"+case])
        out=buf.getvalue()
        print(case,old,"=>",new,out.strip().splitlines()[-1],next((s[:110] for s in out.splitlines() if s.startswith("E ")), ""))
        assert rc==1
    finally:
        setattr(cls,method,original)
