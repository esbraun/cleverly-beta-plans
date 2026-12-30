"""Original three-fold rank witness outside pytest, expected to stop at the fit."""
from tests.unit.test_score_silent_cells import frame, pattern, pair_of, pytest
d=frame(pattern(240,0.,1.),seed=21)
s=.15+.25*d.W
a=pair_of(d.assign(S=s),'log_ratio',pytest.MonkeyPatch(),cross_fit=True,n_folds=3)(s,s+1e-5)
print(a.status,a.span)
