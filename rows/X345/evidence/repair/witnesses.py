"""Call the three regression tests on each source tree using the same test functions."""
from pathlib import Path
import sys
import traceback
import warnings
import cleverly
from tests.unit import test_constant_arm_any_outcome as cases

warnings.filterwarnings("ignore")
source = Path(cleverly.__file__).resolve().relative_to(Path.cwd().parent)
print(source.as_posix())
assert source.parts[0] == sys.argv[1]
for test in (cases.test_weighted_fifths, cases.test_fit_scale_by_stratum,
             cases.test_modifier_scale_by_stratum):
    try:
        test()
    except AssertionError as exc:
        print(test.__name__, "failed", traceback.extract_tb(exc.__traceback__)[-1].line)
        assert source.parts[0] == "ref-9318aa3d"
    else:
        print(test.__name__, "passed")
        assert source.parts[0] == "tmle"
