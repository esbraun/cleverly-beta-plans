"""Local in-memory experiment only. No source edits."""
import inspect
import numpy as np
from cleverly import effect_curves as ec

base = ec.score_assessment

def unit(s, w):
    x = np.where(w > 0, s, 0.)
    m = np.max(abs(x))
    if np.ptp(x[w>0]) == 0:
        raise ec.DataError("constant score on positive mass")
    return x/m, m

def edit(fn, changes, env):
    src = inspect.getsource(fn)
    for before, after in changes:
        assert before in src, before
        src = src.replace(before, after)
    exec(src, env)
    return env[fn.__name__]

def prototype():
    env = vars(ec).copy() | dict(unit=unit)
    edit(ec._log_ratio_numerators, [
        ("for s, beta in zip(scores, betas, strict=True):", """for j, (s, beta) in enumerate(zip(scores, betas, strict=True)):
        raw = originals[j]
        length = max(1., np.max(abs(raw)))"""),
        ("np.logaddexp(0.0, -s)", "np.logaddexp(0.0, -raw)/length"),
        ("np.logaddexp(0.0, s)", "np.logaddexp(0.0, raw)/length"),
    ], env)
    edit(ec._alternate_log_ratio, [], env)
    edit(ec._target_scores, [], env)
    return edit(base, [
        ("targeted = _target_scores(fit, data, arrays,", """global originals
    originals = [np.where(data.weights>0, a, 0.) for a in arrays]
    arrays = originals
    units, lengths = zip(*(unit(a, data.weights) for a in arrays))
    targeted = _target_scores(fit, data, units,"""),
        ("phi = np.column_stack([np.ones(n), s])",
         "phi = np.column_stack([np.ones(n), units[len(blocks)]])"),
        ("        estimates = {\n            label: estimate(label, psi, curve, single_support)",
         """        factor = 1 / lengths[index]
        tag, value, first = block[2]
        block[2] = tag, value * factor, first * factor
        estimates = {
            label: estimate(label, psi, curve, single_support)"""),
        ("                estimates[label] = replace(\n                    estimate(label, psi, own, single_support),\n                    **record.coefficient(column, curve),",
         """                kwargs = record.coefficient(column, curve)
                if column%3==2:
                    own = own * factor
                    kwargs.update(deciding=(DecidingCombination(record.design,
                        kwargs['deciding'][0].coefficients * factor),),
                        score_offset=float(own.mean() - curve.mean()))
                estimates[label] = replace(
                    estimate(label, psi, own, single_support),
                    **kwargs,"""),
    ], env)

trial = prototype()

# Second option. Test calibration on its own invariant span. Retain the
# first solve for risks. Zero risk slots here are unused placeholders.
def calibration_only():
    env=trial.__globals__.copy()
    def columns(scores, betas):
        left, right = [], []
        for s,b in zip(scores,betas,strict=True):
            e=ec.expit(b[0]+b[1]*s)
            left.extend((e-1,s*(e-1)))
            right.extend((e,s*e))
        return np.column_stack(left),np.column_stack(right)
    env["_log_ratio_numerators"]=columns
    edit(ec._alternate_log_ratio, [], env)
    edit(ec._target_scores, [], env)
    # Calibration-only leverage block (risk slots zeroed before correction).
    def correct(fit,data,pooled,w,loadings,arm):
        z = np.zeros_like(w)
        only = [item._replace(risk=(z,z), plug_in=z) for item in loadings]
        return ec._corrected_scores(fit,data,pooled,w,only,arm)
    env["_corrected_scores"]=correct
    return type(trial)(trial.__code__, env, trial.__name__, trial.__defaults__, trial.__closure__)

cal=calibration_only()
cal.__kwdefaults__=trial.__kwdefaults__
