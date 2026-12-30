from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
from tests.unit.test_replicate_weights_longitudinal import _jk1_frame, _glm_ltmle, KW
from cleverly.longitudinal.data import LongitudinalData
from cleverly.learners.crossfit import Folds
import warnings
warnings.simplefilter("ignore")
frame, design = _jk1_frame(seed=3)
data = LongitudinalData.from_frame(frame, replicates=design, **KW)
p = frame.psu.to_numpy()
for splits in [(Folds(p%3,3), Folds(p//3,3)), (Folds(p%3,3),), (Folds(p%5,5),)]:
    try:
        r = _glm_ltmle(replicate_variance="refit").refit(data, frozen_folds=splits)
        print(len(splits), splits[0].n_folds, "returned", len(r.repeats))
    except Exception as ex:
        print(len(splits), splits[0].n_folds, type(ex).__name__, str(ex)[:75])
