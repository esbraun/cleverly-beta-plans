import warnings, sys
import pytest
import cleverly
assert "beta-x13" in cleverly.__file__
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
from cleverly.longitudinal import sequential
from tests.e2e import test_ltmle as e2e
warnings.simplefilter("ignore")
real = sequential.StitchedInitial

def every_fold(**kwargs):
    kwargs["constant_folds"] = {time: (1, 2) for time in kwargs["initial"]}
    return real(**kwargs)

suite = e2e.TestCompetingRisks()
crossed_reads = {}
orig = suite._in_fold_reads
def spy(result):
    out = orig(result)
    crossed_reads.setdefault("calls", []).append(out)
    return out
suite._in_fold_reads = spy
suite.test_a_rare_cause_fits_at_one_fold_and_at_two()
print("unmutated reads:", crossed_reads["calls"][0])
crossed_reads.clear()
with pytest.MonkeyPatch.context() as mp:
    mp.setattr(sequential, "StitchedInitial", every_fold)
    try:
        suite.test_a_rare_cause_fits_at_one_fold_and_at_two()
        print("MUTATION (every fold flagged) SURVIVES; reads:", len(crossed_reads["calls"][0]))
    except AssertionError as e:
        print("mutation caught", e)
