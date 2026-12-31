from pathlib import Path
import subprocess
paths=['src/cleverly/'+f+'.py' for f in ['inference/_hidden','inference/influence','inference/results','inference/policy','estimators/tmle','longitudinal/estimator']]
diff=['git','diff','61b1a14a..83bee4ba4e26bfa47c076001bf083963fe3badc5','--',*paths]
x=subprocess.check_output(diff,text=True,encoding='utf8')
print(*diff)
for line in x.splitlines():
    if line.startswith('diff --') or (line.startswith(('+','-')) and any(k in line for k in ['_record','_hidden','_added','_flag','_DROPPED','hidden_variance','_over_limit','HIDDEN_FLAG','_groups('])):
        print(line)
print("no diff",*[f for f in paths if 'diff --git a/'+f+' ' not in x])

