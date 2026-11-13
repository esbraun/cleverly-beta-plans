import warnings, pickle; warnings.simplefilter('ignore')
import cleverly.longitudinal.separable as S
cap={}
orig=S.walk_separable
def w(start, inputs, targets, **k):
    cap.update(start=start, inputs=inputs, targets=targets, k=k); return orig(start, inputs, targets, **k)
S.walk_separable=w
import tests.unit.test_separable_effects_law as t
t._fit(n_folds=2, random_state=163)
pickle.dump(cap, open('/tmp/claude-0/-home-user/26855295-e998-5545-aeb6-1f462fe95998/scratchpad/sep/cap.pkl','wb'))
print(cap['k'], len(cap['targets']))
