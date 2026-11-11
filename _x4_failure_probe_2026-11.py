import os, time, platform, subprocess, warnings
warnings.simplefilter("ignore")
from tests.studies import longitudinal_sdr_properties as p
NEW=("sequential_double_robustness/both_correct__n_4800","sequential_double_robustness/P_C__n_4800","weighted_calibration/selection_weighted_n2400")
print("commit", subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip())
print("command: failure_probe(2_000, n_jobs=4, fit_sets=NEW_FIT_SETS)  host cores", os.cpu_count(), "python", platform.python_version())
print({k:(n,r) for f,l,_,n,r,_ in p.FIT_SETS for k in [f"{f}/{l}"] if k in NEW})
t=time.time(); c=p.failure_probe(2_000, n_jobs=4, fit_sets=NEW); w=time.time()-t
print("counts", c); print(f"wall {w:.0f} s")
