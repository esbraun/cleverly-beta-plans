"""Collect direct readers at 5207cf1. Run in base."""
import ast,re
from pathlib import Path
root=Path("src/cleverly")
out=[]
for p in sorted(root.rglob("*.py")):
    src=p.read_text(encoding="utf8")
    if not re.search("support|_added|_z_clause|serialize|assess",src):continue
    tree=ast.parse(src)
    for f in ast.walk(tree):
        if not isinstance(f,ast.FunctionDef):continue
        name=f.name
        def walk(n):
            yield n
            for c in ast.iter_child_nodes(n):
                if not isinstance(c,ast.FunctionDef):yield from walk(c)
        lines=set()
        for n in walk(f):
            if isinstance(n,ast.Attribute) and n.attr in ("support","_added","support_reason","band_support"):lines.add(n.lineno)
            if isinstance(n,ast.keyword) and n.arg=="support":lines.add(n.lineno)
            if isinstance(n,ast.Call) and re.search("support|experimental_for|qualify_target|with_width|_z_clause",ast.unparse(n.func)):lines.add(n.lineno)
            if isinstance(n,ast.Constant) and n.value in ("support_reason","support","band_support","_added"):lines.add(n.lineno)
        if (p.name=="_support.py" and re.search("Support|reason|label",ast.unparse(f))) or p.name=="serialize.py" or name in ("_z_clause","assess","refute","__getstate__"):lines.add(f.lineno)
        if p.stem=="estimator" and name in ("_replayed_history_labels","_component_support","_draw_estimates","_curve_estimates","_with_support_of","_fitted_replay_matches","_exact_replay_equal","_linear","contrast"):lines.add(f.lineno)
        if not lines:continue
        route="general"
        for pat,r in [(r"summary|summar|plot|assess|refute|to_dict|to_frame|support_notes|support_column|simulation|_z_clause","show"),("serialize|__getstate__","save"),("median|precedent|_record_of|_one_reference_kind","median"),("derived|contrast|transform_estimate|restricted","derived"),("band","band"),("as_reported|carry_support|fewest_rows","splits"),("replay|_with_support_of|restor|sparse|replicate|jackknife","replace"),("target|width|few_event|unseen|status","checks")]:
            if re.search(pat,p.stem+"."+name):route=r
        if name in ("_following_report","_own_estimates","_draw_estimates","_component_support","updated"):route="splits"
        if name in ("taken","_refit_bound","_with_support_of","_curve_estimates","_exact_replay_equal","_fitted_replay_matches"):route="replace"
        if name in ("labelled","restamped","stamp","_msm_estimates"):route="checks"
        if name in ("_linear","contrast"):route="derived"
        if p.parent.name in ("_summary","plotting","validation") or name in ("bootstrap_line","bootstrap_diagnostic_reason","variance_source"):route="show"
        if name=="interval_reference":route="bound ends"
        if name=="median_derived":route="repeated derived"
        if name=="__post_init__" and p.stem=="influence":route="flag"
        if any("_added" in s for s in ast.unparse(f).splitlines()):route+=" / applied T"
        out.append(f"| {p.relative_to(root).as_posix()}:{','.join(map(str,sorted(lines)))} | `{name}` | {route} |")
Path(__file__).with_name("inventory.md").write_text("""# 5207cf1 inventory under src/cleverly

General includes support construction, bootstrap and route-specific checks. Keep ordinary records during composition and show the combined record to readers. Save preserves both. Applied T readers use only the applied amount. The search includes homonyms such as overlap diagnostics and treatment support, which have no interval flag.

The row names follow section 3 item 7. Replace includes replays, splits means carrying the report, checks means status or reason changes, and band includes narrowing. Show and save use the general rule for readers and storage. Derived and repeated derived refer to separate rows. Bound ends and applied T refer to the text following the table. The flag itself is decided in the constructor. Lines give the direct access or the definition for indirect routes. The original field declaration is inference/influence.py:2733.

| File and access lines | Function | Item 7 |
|---|---|---|
"""+"\n".join(out)+"\n",newline="\n")
