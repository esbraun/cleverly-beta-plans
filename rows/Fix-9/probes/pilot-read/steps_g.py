"""Replay classifier_G_n2000 draws where the steps raised the ratio error: where the error sits.

For each draw: the ratio with and without the steps, the rows carrying the squared error, their
dose, the step column's value at the observed dose and at the policy dose, and the training-fold
bound the column reads."""
import sys, warnings
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
import numpy as np
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits, mtp_density_tails_pilot as pilot
from cleverly.learners.crossfit import make_folds

case = sys.argv[1]; r = int(sys.argv[2])
frame = law.draw(fits.law_of(case), 2_000, pilot.seed(f"classifier_{case}_n2000", r))
w1, w2, a, _ = law.columns(frame)
r0 = fits.true_ratio(case, a, w1, w2)
out = {}
for enabled in (True, False):
    ratio = fits.classifier_ratio(case, frame, with_steps=enabled)
    out[enabled] = ratio
    err = (ratio - r0) ** 2
    print(f"{case} draw {r} steps={enabled}: ratio error {fits.ratio_error(case, ratio, frame):.4f}; "
          f"top-10 share {np.sort(err)[::-1][:10].sum()/err.sum():.3f}; mean r_n {ratio.mean():.3f} mean r0 {r0.mean():.3f}")
d = (out[True] - r0) ** 2 - (out[False] - r0) ** 2
order = np.argsort(-d)
folds = make_folds(len(frame), fits.POINT_FOLDS, random_state=0)
fold_of = np.empty(len(frame), dtype=int); mins = []; maxs = []
for k, (train, test) in enumerate(folds):
    fold_of[test] = k; mins.append(a[train].min()); maxs.append(a[train].max())
print("  train min/max by fold:", np.round(mins, 2).tolist(), np.round(maxs, 2).tolist())
print("  rows where the steps add most squared error:")
for i in order[:8]:
    k = fold_of[i]
    print(f"   a={a[i]:+.3f} c={law.centre(w1[i], w2[i]):.2f} r0={r0[i]:.3f} with={out[True][i]:.3f} without={out[False][i]:.3f} "
          f"step(obs)={int(a[i]-1 >= mins[k])} step(policy)={int(mins[k] <= a[i] <= maxs[k])}")
by = np.digitize(a, np.quantile(a, [0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99]))
print("  added squared error by dose band (quantile cuts 1,5,25,50,75,95,99%):", np.round([d[by == b].sum() for b in range(8)], 3).tolist())
