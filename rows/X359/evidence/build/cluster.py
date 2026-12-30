from pathlib import Path
import sys,importlib.util,cleverly,warnings
warnings.simplefilter("ignore")
root=Path.cwd()
tree=sys.argv[1]
module=Path(cleverly.__file__).resolve().relative_to(root)
assert module==Path(tree+"/src/cleverly/__init__.py")
print(module.as_posix())
spec=importlib.util.spec_from_file_location("probe",root/"tmle/tests/diagnostics/x359_projection/run.py")
probe=importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)
if tree=="tmle":
    probe.planted()
print(len(probe.tasks()),"tasks")
for count in (20,30,39):
    probe.refit(root/"tmp/x359-timing"/tree,"equal10",count,2)
