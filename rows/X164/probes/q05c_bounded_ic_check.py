"""Review check: on a bounded (default g_bounds) LTMLE fit, compare the reported SE of
ey[never @ t=5] with the SE of the same fit's IC rebuilt with unbounded weights."""
import sys, warnings, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__file__))
import _law5
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import Repeated
from cleverly.longitudinal import LTMLE
for seed in map(int, sys.argv[1:]):
    frame = _law5.draw(32000, seed)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=1,
                  outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
                  treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000),
                  random_state=seed, simultaneous=False).fit(frame, outcome=Repeated([f"Y{t}" for t in range(1, 6)]), **_law5.roles())
    fits = r.fits if hasattr(r, "fits") else None
    if seed == int(sys.argv[1]):
        print(type(fits), list(fits)[:20] if fits is not None else None)
    for key, f in fits.items():
        if f.horizon != 5 or "never" not in str(f.regimen.label):
            continue
        n = len(f.influence_curve_scaled)
        ic = f.influence_curve_scaled
        unb = f.steps[0].value - f.psi_scaled
        clipped_rows = np.zeros(n, bool)
        for s in f.steps:
            w = np.where(s.trained_on, 1.0 / f.cumulative_unbounded[:, s.time - 1], 0.0)
            unb = unb + w * (s.pseudo_outcome - s.targeted)
            clipped_rows |= s.trained_on & (f.cumulative_unbounded[:, s.time-1] != f.cumulative[:, s.time-1])
        print(seed, key, "psi", round(f.psi_scaled, 4), "se_bounded_ic", round(ic.std()/np.sqrt(n), 5),
              "se_unbounded_weight_ic", round(unb.std()/np.sqrt(n), 5), "rows clipped at any node", clipped_rows.sum(),
              "reported", r.estimates["ey_regimen[never @ t=5]"].std_error)
