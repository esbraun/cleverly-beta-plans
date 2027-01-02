"""Run from the workspace root. Select nearby cases in shared modules."""
import ast
from pathlib import Path
import re
from tests.tiers import tier_of
root=Path("tmle/tests/unit")
full="""adaptive_iptw_api adaptive_iptw_exact adaptive_iptw_support adaptive_iptw_surface adaptive_iptw_fold_mechanism_cache bounded_mechanism fluctuation_score point_memory_guard baseline_memory_guard""".split()
secondary="foldwise regimes composite repeats refute truncation refusals status untrainable".split()
already=["adaptive_iptw_"+s for s in secondary]+["estimator_invariances"]
avoid="""adaptive_iptw_composite_l3_reading adaptive_iptw_pairing_design adaptive_iptw_regime_missing_crossfit_design adaptive_iptw_repeats_design adaptive_iptw_repeats_shards adaptive_iptw_study_design canonical_regenerate method_evidence property_loops point_only_scenarios point_ratio_evidence""".split()
files=sorted(p for p in root.glob("test_*.py") if re.search(r"AdaptiveIPTW|adaptive_iptw|_iptw\(|_solve_key|_tilt_fold_slab|iptw_module|estimators.iptw|fit_iptw",p.read_text()))
shared=[p for p in files if tier_of(p)!="static" and p.stem[5:] not in full+already+avoid]
nodes=[]
modnames=[]
for path in shared:
    tree=ast.parse(path.read_text())
    modnames.append(path.name)
    def names(n):
        return {x.id for x in ast.walk(n) if isinstance(x,ast.Name)}|{x.arg for x in ast.walk(n) if isinstance(x,ast.arg)}
    def relevant(n):
        return re.search(r"iptw|adaptive_ip|REVIEWED|UNPREVIEWED",ast.unparse(n),re.I)
    helpers=set()
    for _ in range(4):
        for n in tree.body:
            if relevant(n) or names(n)&helpers:
                if isinstance(n,(ast.ClassDef,ast.FunctionDef)): helpers.add(n.name)
                if isinstance(n,(ast.Assign,ast.AnnAssign)): helpers.update(x.id for x in ast.walk(n) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store))
    for n in tree.body:
        if not isinstance(n,(ast.ClassDef,ast.FunctionDef)):continue
        if n.name.startswith(("test_","Test")) and n.name in helpers:
            nodes.append(f"tests/unit/{path.name}::{n.name}")
    if not any(path.name in node for node in nodes):
        print("no direct node",path.name)
nodes.append("tests/unit/test_adaptive_iptw_study_design.py::TestConvergenceAccounting::test_a_capped_fit_reports_itself_unconverged")
out=Path(__file__).parent
(out/"shared.txt").write_text("\n".join(nodes)+"\n")
(out/"nearest.txt").write_text("\n".join("tests/unit/test_"+s+".py" for s in full)+"\n")
print(len(nodes),len(shared))
nodes=[n for n in nodes if "plotting_result_matrix" not in n]
nodes.append("tests/unit/test_evalue_part_g.py::TestTheDerivedRatioOnEveryMethod")
(out/"shared.txt").write_text("\n".join(nodes)+"\n")
covered={n.split("::")[0] for n in nodes}
covered.update("tests/unit/test_"+s+".py" for s in full+already+["plotting_result_matrix","capability_row_sweep"])
candidates={Path(s) for s in Path("allfiles").read_text().splitlines()}
rest=sorted(str(p.relative_to("tmle")) for p in candidates if tier_of(p)!="static" and str(p.relative_to("tmle")) not in covered)
(out/"omitted.txt").write_text("\n".join(rest)+"\n")
print(len(rest),"omitted")
