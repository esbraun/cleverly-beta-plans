"""Run the map with scoped diffs and stage an offline docs build under tmp."""
import shutil
from pathlib import Path
import cleverly
from tests import docs_impact as d

print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()).as_posix())
git=d.git
def restricted(command,*args,**kwargs):
    if command=="diff":
        args+=("--","src","tests/unit","docs")
    return git(command,*args,**kwargs)
d.git=restricted
body = """Docs-waiver: docs/technical-reference/adaptive-iptw.md: The estimator and its design requirements are unchanged. The inference reference defines the tolerance.
Docs-waiver: docs/technical-reference/conditional-effects.md: The page already assigns a group effect its own group and a split tie to both sides.
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: The arm and score rules remain the same. The inference reference owns the scale.
Docs-waiver: docs/user-guide/conditional-effects.md: No score definition, input or interpretation changes. The repair enforces the existing group rule.
Docs-waiver: docs/user-guide/sensitivity.md: The fallback checks an unreported mean by the same inference rule as a reported one. Bound definitions and use are unchanged."""
print(d.render(d.check("HEAD",body,worktree=True),d.parse_waivers(body)[0],ci=False))
dest=Path("../tmp/repair345docs")
shutil.copytree("docs",dest/"docs",dirs_exist_ok=True)
shutil.copyfile("noxfile.py",dest/"noxfile.py")
with (dest/"docs/conf.py").open("a",encoding="utf-8",newline="\n") as f:
    f.write("\nintersphinx_mapping = {}\n")
