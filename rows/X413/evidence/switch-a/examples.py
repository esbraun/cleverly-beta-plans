from tests.unit._capability_sweep_support import fit_binary, fit_few_clusters, fit_ordinary
for f in (fit_binary, fit_few_clusters, fit_ordinary):
    r=f()
    print(f.__name__,str(r.summary())[:1050])
    for n,e in r.estimates.items():print(n,e.cautions,e.assumptions)
