
    for bound in (.0001, .001, .01, .05, .20):
        replay = estimator_module._refit_bound(r, r.repeats[0], (bound, 1.0))
        e = replay.estimates
        d = e[c.name]
        checks = [e[x.name], e[y.name], d, *d.components, e["risk_regimen[a @ t=2]"]]
        print("replay", bound, arm, [round(float(z.psi),6) for z in checks],
          [z.supplies_inference for z in checks], [z.support.reason.count(POLICY_TIE) for z in checks])
