"""Restore separate appends in memory and call every new regression case."""

import inspect
from pathlib import Path
import warnings

import cleverly
from cleverly._summary._estimates import estimates_table
from tests.unit.test_summary_contract import test_skew_note_covers_both_interval_rules

assert Path(cleverly.__file__).resolve().parents[2] == Path.cwd()
warnings.simplefilter("ignore")
source = inspect.getsource(estimates_table)
joined = 'notes.append(note("skew_widened", " ".join(sentences)))'
assert source.count(joined) == 1
split = 'notes.extend(note("skew_widened", sentence) for sentence in sentences)'
namespace = {}
exec(source.replace(joined, split), estimates_table.__globals__, namespace)
estimates_table.__code__ = namespace["estimates_table"].__code__
folder = Path("../tmp/mutation396")
folder.mkdir(exist_ok=True)
for other in [("ate",), ("par",), ("paf",), ("ate", "par", "paf")]:
    for repeats in (1, 3):
        try:
            test_skew_note_covers_both_interval_rules(other, repeats, folder)
        except ValueError as exc:
            assert (
                "two notes share a code" in str(exc)
                and str(exc).count("skew_widened") == 2
            )
            print(other, repeats, "caught duplicate skew_widened")
        else:
            raise AssertionError((other, repeats))
print("All eight cases rejected the second note")
