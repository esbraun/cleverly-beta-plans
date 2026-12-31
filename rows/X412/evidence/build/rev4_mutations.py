"""Change one function body at a time and restore it even on an unexpected failure."""

import inspect
import textwrap
import traceback
from pathlib import Path

import cleverly
import pytest
from cleverly.validation import interval_check as ic
from tests.studies import interval_reading as reading
from tests.unit import test_interval_check as check, test_interval_screen as screen

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")


def mutate(fn, before, after, test, *args):
    source = textwrap.dedent(inspect.getsource(fn))
    assert source.count(before)==1
    ns = {}
    exec(source.replace(before,after),fn.__globals__,ns)
    body = ns[fn.__name__]
    old = fn.__code__
    try:
        fn.__code__ = (body.fget if isinstance(body,property) else body).__code__
        with pytest.MonkeyPatch.context() as patch:
            if test.__module__ == check.__name__:
                args += (patch,)
            test(*args)
    except AssertionError as exc:
        frame = traceback.extract_tb(exc.__traceback__)[-1]
        assert Path(frame.filename).stem.startswith("test_interval")
        print(test.__name__,before,"->",after,"AssertionError",frame.lineno)
    else:
        raise AssertionError("missed mutation")
    finally:
        fn.__code__ = old


mutate(ic.IntervalCheckRow.coverage_range.fget,"np.nan, np.nan","0, 1",check.test_counts)
for setting,opts in [
    ("n_folds = 4",{"repeats":3}),
    ("repeats = 1",{"repeats":3}),
    ("cv_evaluation = False",{"cv_evaluation":True}),
]:
    mutate(ic.check_interval,"engine.n_bootstrap = 0","engine."+setting,check.test_first_split,opts)
mutate(ic._one,"int(fit_seed.generate_state(1)[0])","88",check.test_first_split,{"repeats":3})
mutate(reading.flags,'10 * r["covered"] <','10 * r["covered"] <=',screen.test_denominators)
mutate(reading.flags,'10 * r["shown"] <','10 * r["shown"] <=',screen.test_denominators)
mutate(reading.decision,"42 <=","42 <",screen.test_second_batch)
mutate(reading.decision,"hits >= 96","hits > 96",screen.test_second_batch)
mutate(reading.decision,"hits <= 6","hits < 6",screen.test_ordinary)
mutate(reading.rates,'sample["shown"] if','n if',screen.test_fisher)
mutate(reading.rates,"all(map","any(map",screen.test_fisher)
mutate(reading.compare,"1e-10","1e-9",screen.test_grid)
mutate(reading.compare,"p <= ALPHA","p <= .001",screen.test_grid)
mutate(reading.compare,'list(actual','sorted(actual',screen.test_grid)
print("All mutations detected and restored")
