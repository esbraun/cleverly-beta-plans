from pathlib import Path
import cleverly
from cleverly.inference.bootstrap import run_bootstrap,run_index_bootstrap
from cleverly.data import CausalData
from tests.unit.test_projection_fold_rank import frame
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
data=CausalData.from_frame(frame([]), outcome='Y',treatment='A',covariates=['W'])
for run in (run_bootstrap,run_index_bootstrap):
    draws=iter([{}, {'m':(1.,1.)}, {'m':(2.,1.)}])
    q=run(data,lambda _:next(draws),n_replicates=3,random_state=0,_targets=('m',))
    print(run.__name__,q._first_success,q.draws['m'])
    assert q._first_success==frozenset()
