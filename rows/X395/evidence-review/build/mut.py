"""Deliberate changes, one copy of src each; prints which tests of the change's own file fail."""
import subprocess, shutil, sys, os, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path("/home/user/wt/x395"); B=Path("/home/user/wt/rev/mut")
I="inference/influence.py"; Bs="estimators/base.py"; Tm="estimators/tmle.py"
M=[
("no change",I,"",""),
("median drops the mark",I,"            _static_rr=all(part._static_rr and part.n_clusters == part.n for part in parts),\n",""),
("inference not asked",I,"            and self.supplies_inference\n            and self.scale == \"ratio\"\n            and self.transform is None\n            and self.psi","            and self.scale == \"ratio\"\n            and self.transform is None\n            and self.psi"),
("replicates allowed",I,"            and self.replicate is None\n            and self.reference_df is None\n            and not self.curve_t_reference\n            and self.acceleration is not None\n            and math","            and self.reference_df is None\n            and not self.curve_t_reference\n            and self.acceleration is not None\n            and math"),
("wider t when on",I,"            return (math.inf if df is None else float(df)), float(self.acceleration)","            df = max(self.small_sample_df or 5.0, 5.0)\n            return float(df), float(self.acceleration)"),
("stratum loses the mark",Tm,"                    _static_rr=data.cluster is None and estimate._static_rr,\n",""),
("tilt loses the mark","sensitivity/_tilt_targeting.py","if scale == \"ratio\" and reported._static_rr and cluster is None:","if False:"),
("ratio() marks clusters",Bs,'arm_ratio == "rr" and self.config.family == "binomial" and self.data.cluster is None','arm_ratio == "rr" and self.config.family == "binomial"'),
("fold mean loses the mark",Tm,"            _static_rr=cluster is None and all(part._static_rr for part in parts),\n",""),
("fold status loses the mark",Tm,"            _static_rr=source is not None\n            and source._static_rr\n            and estimate.n_clusters == estimate.n,\n",""),
("two-phase loses the mark","estimators/two_phase.py","        _static_rr=cluster is None and estimate._static_rr,\n",""),
("iptw stratum loses the mark","estimators/iptw.py","                        _static_rr=data.cluster is None and estimate._static_rr,\n",""),
("diagnostic reset keeps the mark","sensitivity/_limits.py","            _static_rr=False,\n",""),
("ratio() marks odds ratios",Bs,'arm_ratio == "rr" and self.config.family','arm_ratio is not None and self.config.family'),
("ratio() marks continuous",Bs,'arm_ratio == "rr" and self.config.family == "binomial" and','arm_ratio == "rr" and'),
("native marks policies","targets/builtin.py","        and ctx.regimes is None\n        and ctx.policies is None\n        and ctx.incremental is None\n",""),
]
def one(k):
    name,f,a,b=M[k]; d=B/str(k); shutil.rmtree(d,ignore_errors=True); shutil.copytree(S/"src/cleverly",d/"cleverly"); shutil.copytree(S/"tests",d/"t"/"tests",symlinks=True,ignore=shutil.ignore_patterns("canonical")) if False else None
    p=d/"cleverly"/f; s=p.read_text(); assert s.count(a)>=1 or not a,(name,s.count(a))
    if a: assert s.count(a)==1,(name,s.count(a)); p.write_text(s.replace(a,b))
    e=dict(os.environ,PYTHONPATH=f"{d}:{S}",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
    t=[f"{S}/tests/unit/test_static_rr_interval.py"]+sys.argv[1:]
    r=subprocess.run(["/home/user/wt/lib/.venv/bin/python","-m","pytest","-q","-p","no:cacheprovider","--no-header","-o","pythonpath=",f"--rootdir={S}",*t],cwd=S,env=e,capture_output=True,text=True)
    src=subprocess.run(["/home/user/wt/lib/.venv/bin/python","-c","import cleverly;print(cleverly.__file__)"],env=e,capture_output=True,text=True,cwd="/tmp").stdout
    assert str(d) in src,src
    F=re.findall(r"^FAILED \S+::(\S+)",r.stdout,re.M); shutil.rmtree(d)
    return f"{name:32} {'CAUGHT '+', '.join(F) if F else 'survives'} | {r.stdout.strip().splitlines()[-1]}"
with ThreadPoolExecutor(4) as x:
    for l in x.map(one,range(len(M))): print(l,flush=True)
