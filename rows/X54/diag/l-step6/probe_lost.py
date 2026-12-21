import sys, collections, warnings
from tests.studies import clustered_panel_laws as law
from tests.studies import few_cluster_longitudinal_designs as s
J = int(sys.argv[1]); reps = int(sys.argv[2])
for d in law.DESIGNS:
    counts = collections.Counter()
    for rep in range(reps):
        frame = law.draw(d, J, "unequal40", 1000 + rep)
        for fit in s.fits_of(d, J):
            try:
                _, dropped = s.fit_draw(d, frame, J, s.family_of(fit), s.mechanism_of(fit))
                counts[(fit, "ok" if not dropped else "drop:" + "+".join(dropped))] += 1
            except Exception as e:
                msg = str(e)
                tag = "censoring" if "censoring model" in msg else "treatment" if "treatment model" in msg else "never" if "regimen 'never'" in msg else type(e).__name__ + ":" + msg[:40]
                counts[(fit, "LOST:" + tag)] += 1
    bad = {k: v for k, v in counts.items() if k[1] != "ok"}
    print(d.name, dict(sorted(bad.items())), flush=True)
