import sys, warnings, pickle; warnings.simplefilter('ignore')
sys.path.insert(0, '.')
import cleverly.longitudinal.separable as S
cap = {}
orig = S.walk_separable
def w(start, inputs, targets, **k):
    cap.update(start=start, inputs=inputs, targets=targets, k=k)
    return orig(start, inputs, targets, **k)
S.walk_separable = w
which, idx = sys.argv[1], int(sys.argv[2])
if which == 'unit':
    import tests.unit.test_separable_effects_law as t
    r = t._fit(n_folds=2, random_state=idx)
else:
    from tests.studies import separable_effects as s
    frame, _ = s.draw_scenario('cross_fitted', s.STUDY.n, idx)
    r = s.fit(frame, 'cross_fitted')
rec = r.fits[next(iter(r.fits))].hazard
print(which, idx, rec.converged, rec.failure, rec.trace[-1], cap['k'])
pickle.dump(cap, open(f'/tmp/claude-0/sep/cap_{which}_{idx}.pkl', 'wb'))
