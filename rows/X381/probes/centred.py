"""Shared fit in centred coordinates. Only copies of functions are changed."""
from unit import edit, ec, np, base
from oracle import t, stats


def centre(s, weights):
    use = weights > 0
    x, w = s[use], weights[use]
    r = x - x[0]
    m = np.average(r, weights=w)
    h = r - m
    peak = np.max(abs(h))
    if peak == 0:
        raise ec.DataError("constant on positive mass")
    d = peak * np.sqrt(np.average((h / peak)**2, weights=w))
    z = np.zeros_like(s)
    z[use] = h / d
    return z, np.array([[1., -(x[0]+m)/d], [0., 1./d]])


def prototype():
    env = vars(ec).copy() | dict(centre=centre)
    edit(ec._log_ratio_numerators, [
        ("for s, beta in zip(scores, betas, strict=True):", """for j, (s, beta) in enumerate(zip(scores, betas, strict=True)):
        raw = originals[j]
        length = max(1., np.max(abs(raw)))"""),
        ("np.logaddexp(0.0, -s)", "np.logaddexp(0.0, -raw)/length"),
        ("np.logaddexp(0.0, s)", "np.logaddexp(0.0, raw)/length"),
    ], env)
    edit(ec._alternate_log_ratio, [], env)
    edit(ec._target_scores, [], env)
    # Pattern membership and the raw intercept's zero cells use the uncentred score.
    import inspect
    src = inspect.getsource(ec._SilentScores).replace(
        "phi = self.loadings[index].phi",
        "phi = np.column_stack([np.ones(self.weights.size), self.scores[index]])")
    exec(src, env)
    return edit(base, [
        ("targeted = _target_scores(fit, data, arrays,", """global originals
    arrays = originals = [np.where(data.weights>0, a, 0.) for a in arrays]
    units, maps = zip(*(centre(a, data.weights) for a in arrays))
    targeted = _target_scores(fit, data, units,"""),
        ("phi = np.column_stack([np.ones(n), s])",
         "phi = np.column_stack([np.ones(n), units[len(blocks)]])"),
        ("        estimates = {\n            label: estimate(label, psi, curve, single_support)",
         """        T = maps[index]
        values = T @ np.array([p[1] for p in block[1:]])
        firsts = T @ np.array([p[2] for p in block[1:]])
        for j in range(2):
            block[j+1] = block[j+1][0], values[j], firsts[j]
        estimates = {
            label: estimate(label, psi, curve, single_support)"""),
        ("                estimates[label] = replace(\n                    estimate(label, psi, own, single_support),\n                    **record.coefficient(column, curve),",
         """                kwargs = record.coefficient(column, curve)
                if column%3:
                    row = np.zeros(record.curve.shape[1])
                    row[3*index+1:3*index+3] = T[column%3-1]
                    own = record.curve @ row
                    kwargs.update(deciding=(DecidingCombination(record.design,row),),
                        score_offset=float(own.mean() - curve.mean()))
                estimates[label] = replace(
                    estimate(label, psi, own, single_support),
                    **kwargs,"""),
    ], env)


trial = prototype()


if __name__ == "__main__":
    fit,data,d = t.six()
    s = d.S.to_numpy()
    old = t.SIX_QI
    try:
        t.SIX_QI = t.SIX_Q
        oracle,_ = t.six_fit(d)
    finally:
        t.SIX_QI = old
    for scale in ["difference","log_ratio"]:
        print(scale,t.six_truth(t.SIX_Q, scale, (t.S6,)))
        for u in [1.,1e-12,1e12]:
            for fn,f,label in [(base,fit,"base"),(trial,fit,"centred"),(trial,oracle,"truth")]:
                a=fn(f,data,{"S":s*u},scale=scale)
                print(u,label,stats(a,u),a.status)
