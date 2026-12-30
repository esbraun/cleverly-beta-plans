from pathlib import Path
import shutil
out=Path("scratch/guards/src/cleverly")
shutil.copytree("tmle/src/cleverly",out)
p=out/"longitudinal/estimator.py"
s=p.read_text().replace("if len(draws) > 1 and declares_fold_average","if False and declares_fold_average")
s=s.replace("if route is not None and len(draws) > 1:", "if False:")
s=s.replace("support=with_policy_tie(estimate.support)","support=estimate.support")
p.write_text(s,newline="\n")
