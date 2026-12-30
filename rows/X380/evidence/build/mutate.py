"""Run one in-memory mutation at a time. Restore each code object in finally."""
from pathlib import Path
import inspect,textwrap,tempfile,contextlib,warnings
import pytest,cleverly
from tests.unit import test_projection_guard as t, test_projection_leverage as old
from cleverly.inference import _projection_leverage as L
from cleverly.estimators import _memory as memory
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
warnings.simplefilter("ignore")
def panel():t.test_panel_limits_use_the_new_reference(33467,"r",-.03881058,.17939352)
def active():t.test_guard_reads_whole_units("crossed")
def rep():t.test_guard_reads_whole_units("bootstrap")
def old_oracle():
    with pytest.MonkeyPatch.context() as mp:old.test_the_corrected_variance_is_unbiased("clusters, weights, folds",mp)
def extras():
    with pytest.MonkeyPatch.context() as mp:t.test_all_additions_and_silent_denominator(mp)
def repeat():
    with pytest.MonkeyPatch.context() as mp:t.test_one_active_split_and_later_readouts(mp,Path(tempfile.mkdtemp()),2)
def peak():
    with pytest.MonkeyPatch.context() as mp:t.test_guard_peak_survives_small_blocks(mp)
def run(label,fn,src,dst,test):
    body=textwrap.dedent(inspect.getsource(fn)).replace("@property\n","")
    assert src in body,(label,src)
    ns={}
    exec("from __future__ import annotations\n"+body.replace(src,dst,1),fn.__globals__,ns)
    original=fn.__code__
    try:
        fn.__code__=ns[fn.__name__].__code__
        test()
    except (AssertionError,pytest.fail.Exception) as e:
        print(label,"detected",type(e).__name__,flush=True)
    else:print(label,"SURVIVED",flush=True)
    finally:fn.__code__=original
F=L._guard_fraction
G=L._guard_curve
bounds=t.test_all_directions_on_the_common_range
exact=t.test_disjoint_coefficient_pays_for_joint_protection
run("T1 reverse root",L._unit_roots,"root = half @","root = inverse @",old_oracle)
run("T1 cross term",L._unit_roots,"variance - cross -","variance -",old_oracle)
run("T1 linear",G,"if fraction == 1:","if True:",exact)
run("T1 X",G,"return Corrected(curve, design)","return Corrected(raw, design)",exact)
run("T2 diagonal",F,"h = b + f + t","b = np.diag(np.diag(b))\n    h = b + f + t",bounds)
run("T2 sign",F,"b - _BENCHMARK","b + _BENCHMARK",bounds)
run("T2 square",F,"1 / max(1.0, float(largest))","1 / max(1.0, float(largest))**.5",bounds)
run("T2 singular",F,"return low","return 1.",bounds)
run("T2 range",F,"1e-12 * max","1.1 * max",bounds)
run("T3 factor",G,"curve = fraction * linear.curve","curve = fraction * linear.curve * _centring_factor(cluster,centring)[:,None]",active)
run("T3 n",G,"len(raw) ** 2","len(raw)",active)
run("T3 units",F,"return 1 / max","return .5 / max",active)
run("T4 last",L.correct,"raw = first_order_curve(pieces,","raw = first_order_curve(pieces[:-1],",panel)
run("T4 point only",L.correct,"return _guard_curve","if cluster is not None: return linear\n    return _guard_curve",panel)
run("T5 additions",L.correct,"jacobian, n, fixed)","jacobian, n, None)",extras)
run("T5 offset",L.Corrected.coefficient,"float(np.mean(self.curve[:, column]) - np.mean(first_order))","0.",active)
run("T6 T",G,"total(weight)","total(None)",rep)
run("T6 rematch",G,"return Corrected(curve, design)","return Corrected(curve @ design.form.change.T, design)",rep)
run("T6 refitted",L.Corrected.keeping,"return Corrected(first_order, design)","return Corrected(self.curve, design)",rep)
run("T7 pooling",G,"if fraction == 1:","if True:",repeat)
run("T8 stale",G,"if design.variance is not None:","if False:",extras)
run("T8 inclusive",L.DecidingDesign.withheld,"silent >","silent >=",extras)
run("T8 label",L.DecidingCombination.silent_label.fget,"LABELLED_SHARE <","LABELLED_SHARE <=",extras)
run("T9 buffer",memory.guard_workspace,"return n * p + max","return max",peak)
run("T9 copy",G,"return linear\n    curve","return Corrected(linear.curve.copy(),design)\n    curve",t.test_inactive_returns_the_same_record)
run("T9 rows",L.correct,"return _guard_curve","if cluster is None: return linear\n    return _guard_curve",t.test_independent_blip_rows)
def hazard():
    with pytest.MonkeyPatch.context() as mp:t.test_hazard_shares_one_active_weight_across_causes(mp)
run("T4 omit cause",G,"return Corrected(curve, design)","curve[:,curve.shape[1]//2:]=0\n    return Corrected(curve,design)",hazard)
run("T4 separate cause",G,"return Corrected(curve, design)","curve[:,curve.shape[1]//2:]=linear.curve[:,curve.shape[1]//2:]\n    return Corrected(curve,design)",hazard)
run("T5 free",L.correct,"first_order_curve(pieces,","first_order_curve([p for p in pieces if p.solves],",extras)
run("T5 loading",L.first_order_curve,"loading = inverse @","loading = -inverse @",extras)
run("T5 mask",L.first_order_curve,"curve[place[rows]]","curve[rows]",active)
run("T6 means",G,"f = _reported(raw,","f = _reported(np.repeat(raw.reshape(40,6,-1).mean(1),6,axis=0),",rep)
from cleverly.inference import results,influence
from cleverly.estimators import serialize
run("T3 independent folds",L.correct,"return _guard_curve(linear, raw, cluster,", "return _guard_curve(linear, raw, cluster*2+pieces[0].fold,",active)
run("T4 stale reference",influence.ClusterReference.reference_df,"design = self.design_df(name, curve, effective)","design = 8.7270559633",panel)
run("T5 subset",results.smooth_contrast,"inputs = [estimates[key] for key in chosen]","__import__('cleverly.inference._projection_leverage',fromlist=[''])._guard_fraction(np.eye(1),np.eye(1),np.eye(1))\n    inputs = [estimates[key] for key in chosen]",repeat)
run("T7 coefficients first",results.median_derived,"total = len(per_draw)","per_draw = [median_estimates(per_draw)]\n    total = len(per_draw)",repeat)
run("T7 reload",serialize.load,"with Path(path)","__import__('cleverly.inference._projection_leverage',fromlist=[''])._guard_fraction(None,None,None)\n    with Path(path)",repeat)
run("T8 manufacture",L.DecidingDesign.withheld,"silent > WITHHELD_SHARE","silent > 1",extras)
run("T8 mask",L._linear_correct,"curve *= _centring_factor(codes, centring)[:, None]","curve *= _centring_factor(codes, centring)[:, None]\n        curve[centring==0]=1",active)
run("T4 changed estimate",influence.ParameterEstimate.__post_init__,'object.__setattr__(self, "small_sample_df"', 'if self.name == "msm_regimen[r]": object.__setattr__(self, "psi", self.psi + .01)\n    object.__setattr__(self, "small_sample_df"',panel)
run("T6 B means",G,"b = _reported(linear.curve,","b = _reported(np.repeat(linear.curve.reshape(40,6,-1).mean(1),6,axis=0),",rep)
run("T9 short replicate workspace",memory.guard_workspace,"max(n * p, report)","report",peak)
run("T3 change with units",F,"return 1 / max","return min(1., float(scale[0])) / max",active)
run("T5 offset piece",L._piece_block,"score = score + piece.offset[rows]","score = score - piece.offset[rows]",extras)

