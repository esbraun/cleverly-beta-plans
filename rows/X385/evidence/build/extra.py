"""Additional saved results, bootstrap and hazard routes. Run per tree."""
from pathlib import Path
src=(Path(__file__).parent/'compare.py').read_text()
# The joint-level witness reads the new helper after fitting. BASE lacks the helper.
pre=src[:src.index("for eng in [")].replace('tree=ast.parse(path.read_text(encoding="utf8")','tree=ast.parse(path.read_text(encoding="utf8").replace("from cleverly.longitudinal.sequential import constant_levels\\n","pass\\n").replace("hits = constant_levels(r.data, next(iter(r.fits.values())))","pass")')
exec(pre.replace('tree=ast.parse(path.read_text(encoding="utf8")','tree=ast.parse(path.read_text(encoding="utf8").replace("blocks, _, bad = parts(x)", "pass")').replace('if ".setattr" in ast.unparse(node):','if ".setattr" in ast.unparse(node) and "fit_networks" not in ast.unparse(node):'))
scratch=root.parent/"tmp"/(root.name+"-saved-estimates")
scratch.mkdir(exist_ok=True)
for option in ("plain","strata","weighted","cluster","missing"):
    route="point_saved/"+option
    ns["test_point_second_paths"](option,scratch)
    if option in ("plain","strata"):continue
    for fast in (True,False):
        route=f"panel_saved/{option}/{fast}"
        ns["test_panel_second_paths"](option,fast,scratch)
for case in ("pooled","joint","one","later"):
    route="hazard_options/"+case
    with pytest.MonkeyPatch.context() as mp:
        ns["test_hazard_routes"](case,mp)
for method in ("hazard","iterated_mean"):
    route="removed/"+method
    ns["test_removed_cause"](method)
route="joint_treatment"
ns["test_joint_treatment"]()
for case in ("mixed","scale","lines","lines3"):
    route="separate_lines/"+case
    ns["test_separate_lines"](case)
exec(src[src.index("dest=here/"):].replace('root.name+".json"','root.name+"-extra.json"').replace('"base.json"','"base-extra.json"'))
