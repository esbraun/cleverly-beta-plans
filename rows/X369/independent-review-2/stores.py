exec(open("scratch/pooled.py").read().replace("    p = ", "    print(r.isotonic_moves)\n    p = " ).replace("    assert all", """
    d=r.repeats[0]
    for s in (d,estimator_module._refit_bound(r,d,r.config.g_bounds)):
        values=[s.estimates[z.name] for z in items]
        values[3]=values[2].components[0]
        print([z.support.reason.count(POLICY_TIE) for z in values])
    assert all"""))
