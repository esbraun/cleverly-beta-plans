from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve() == Path("src/cleverly/__init__.py").resolve()
print("verified", Path.cwd().name)
import warm
from tests.studies.evidence.registry import registered
from tests.studies.evidence.navigation import on_the_grid, render_off_grid
from tests import tiers

items = registered()
slugs = {r.slug for r in items}
grid = Path("docs/technical-reference/method-evidence/validation-grid.md")
lines = [s for s in grid.read_text(encoding="utf8").splitlines() if s.startswith("| ")][2:]
pages = {r.document_path.name for r in items if on_the_grid(r)}
matched = [{p for p in pages if "](" + p in line} for line in lines]
print("registered", len(items), "grid", len(lines), "eligible", len(pages))
assert len(slugs) == len(items)
assert len(lines) == len(pages) and set.union(*matched) == pages and all(len(x)==1 for x in matched)
index = grid.with_name("index.md").read_text(encoding="utf8")
assert all(line in index for line in render_off_grid(items))
assert "msm-cumulative-bound" in slugs and "policy-ratio-interval" not in slugs
assert "policy-ratio-interval" in grid.parent.parent.joinpath("index.md").read_text(encoding="utf8")
assert {"policy_ratio_interval_design", "msm_cumulative_bound_design"} <= tiers.ONCE
assert "coefficient_bound" in tiers.EVERY_WITH_STUDY_IMPORTS
print("grid bijection, off-grid entries, separate policy page and tiers OK")
