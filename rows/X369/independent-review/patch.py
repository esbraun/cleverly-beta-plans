from pathlib import Path
import shutil
out = Path("scratch/mutant/src/cleverly")
shutil.copytree("tmle/src/cleverly",out)
p=out/"longitudinal/estimator.py"
s=p.read_text().replace("tuned_folds, self._held_policies","tuned_folds, None")
p.write_text(s,newline="\n")
