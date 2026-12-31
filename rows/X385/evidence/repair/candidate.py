"""Apply just the proposed hunk to a copy of the function in this process."""

from pathlib import Path
from cleverly.longitudinal import estimator as m
from mixed import run

hunk = Path(__file__).with_name("mixed.patch").read_text().splitlines(keepends=True)[3:]
old = "".join(line[1:] for line in hunk if line[0] in " -")
new = "".join(line[1:] for line in hunk if line[0] in " +")
source = Path(m.__file__).read_text(encoding="utf8")
body = source[source.index("def _observed_course") : source.index("def _level_details")]
assert body.count(old) == 1
exec(body.replace(old, new), vars(m))
for training in (False, True):
    pair = [run(mixed, training) for mixed in (False, True)]
    print(training, [r.estimate.inference for r in pair])
    assert all(r.estimate.supplies_inference == training for r in pair)
print("PASS")
