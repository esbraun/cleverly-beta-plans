from pathlib import Path
import cleverly
print(Path(cleverly.__file__).relative_to(Path.cwd()))
from tests import docs_impact as d,prose
git=d.git
def restricted(command,*args,**kwargs):
    if command=="diff":args+=("--","src","tests/unit","docs")
    return git(command,*args,**kwargs)
d.git=restricted
files=[Path(f).resolve() for f in d.changed("HEAD",worktree=True).paths if f.startswith("docs/")]
current=prose.scan(files)
root=prose.ROOT
prose.ROOT=root.parent/"base"
previous=prose.scan([prose.ROOT/p.relative_to(root) for p in files])
prose.ROOT=root
print("prose",len(files),len(current),len(previous))
for finding in current:
 if not any((f.file,f.rule,f.text)==(finding.file,finding.rule,finding.text) for f in previous):print("changed",finding)
print(d.render(d.check("HEAD","",worktree=True),{},ci=False))
from sphinx.application import Sphinx
import shutil
dest=Path("../tmp/docs8").resolve()
shutil.copytree("docs",dest/"docs",dirs_exist_ok=True)
app=Sphinx(dest/"docs",dest/"docs",dest/"html",dest/"cache","html",confoverrides={'intersphinx_mapping':{}},status=None,warningiserror=True)
app.build()
print("Sphinx status",app.statuscode)
