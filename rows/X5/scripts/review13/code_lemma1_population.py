"""Review 13: the q3+L1u limit in cleverly-tmle's population mode, with its Lemma-1 class.

Reads, never edits, the cleverly-tmle checkout (4f325646d plus another thread's uncommitted step-5
work).  That work changed during this review: first `lemma1_features` took the TRUE nuisances
(`lemma1_blocks(result, estimator, name)`), then the cell's q version (`lemma1_blocks(result,
estimator, name, cell)`).  The script calls whichever signature it finds.  Fits the truth and q3 cells
in sample on the grid, as test_mediation_static_design._fit does, and prints the Lemma-1 blocks'
limit in efficient SD next to the pseudo-learner class (`learner=` TruePseudoRegression) arm.
Usage: PYTHONDONTWRITEBYTECODE=1 python -I code_lemma1_population.py /home/user/cleverly-tmle
"""
import sys
import warnings

root = sys.argv[1]
sys.path[:0] = [root, root + "/src"]
import numpy as np  # noqa: E402
from tests.studies import _mediation_static_law as law  # noqa: E402

model = law.LAWS["S"]
frame = law.grid(model)
w = frame["weight"].to_numpy(); w = w / w.sum()
data = law.mediation_data(model, frame)
effects = law.effect_names(model)


def fit(cell):
    est = law.engine(model, cell, seed=0, population=True)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return est.fit(data), est


truth, _ = fit("truth")
sd = np.array([np.sqrt(np.sum(w * truth[e].influence_curve ** 2) / 2000) for e in effects])
tv = np.array(law.effects(np.array([truth[b].psi for b in law.block_names()])))
res, est = fit("q3")
for label, learner in (("Lemma1Regression (true-nuisance feature)", None),
                       ("pseudo-learner class", lambda t, c, z, b: law.TruePseudoRegression("S"))):
    try:
        blocks, rel = law.lemma1_blocks(res, est, "S", "q3", learner=learner)
        version = "cell-q feature"
    except TypeError:
        blocks, rel = law.lemma1_blocks(res, est, "S", learner=learner)
        version = "true-nuisance feature"
    label = label.replace("true-nuisance feature", version)
    lim = (np.array(law.effects(blocks)) - tv) / sd
    print(f"S q3+L1u, {label}: " + " ".join(f"{x:+.3f}" for x in lim) + f" (relative score {rel:.0e})")
