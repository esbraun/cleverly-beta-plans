"""Run the by-fit design from tmle. One checkpoint per fit set."""

from pilot import out, cache, sys
from tests.studies.x334_design import project

for slug in sys.argv[1:]:
    d = project(slug, out, cache / "chance")
    d.to_csv(out / ("chance-" + slug + ".csv"), index=False, lineterminator="\n")
    print(d.loc[d.probability < 0.99].to_string(index=False))
