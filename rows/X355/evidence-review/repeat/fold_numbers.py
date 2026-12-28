"""The example of plan section 18: the share and the move of a refit."""
from fold_common import *

frame = law(); owner = np.repeat([0, 1, 2], [600, 300, 300])
print("untreated by fold", [int((frame.A1[owner == k] == 0).sum()) for k in range(3)])
for route in (LTMLE, SDR):
    a = fit(route, frame, (0, .3, .6), owner=owner, weights=None, at=at(0, 1))
    b = fit(route, frame, (0, .3, .6), owner=owner, weights=None, at=at(0, 1), eps=.01)
    n = next(iter(a.estimates)); f = next(iter(a.fits.values()))
    print(route.__name__, "share", f.unseen_history.share, "move", (b[n].psi - a[n].psi) / .01)
