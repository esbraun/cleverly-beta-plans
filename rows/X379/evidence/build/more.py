from parity import check,frame,out,digest
from parents import sample,run
import json
for cv,reps in [(False,1),(True,1),(True,3)]:
    check('bounded'+str((cv,reps)),frame(0,1,0),cv,reps,q_bounds=(0.,1.))
for kind in ('sl','boot'):
    for seed in range(6):
        try:
            a,b=run(sample(seed,True),kind,'compare')
        except Exception as exc:
            out[kind+str(seed)]=type(exc).__name__
        else:
            out[kind+str(seed)]=[a if isinstance(a,dict) else a.tolist(),b]
print(json.dumps(out))
