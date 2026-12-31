"""Eight mutations of the reviewer. Run from the library root on a clean tree; each file is restored."""
import subprocess,sys
M={
"mapped-slope":("src/cleverly/inference/influence.py","bound=self.bound * slope**2","bound=self.bound * abs(slope)"),
"shared-one-residual":("src/cleverly/inference/_hidden.py","full * (slopes[0] * one.residuals[k] + slopes[1] * zero.residuals[k])","full * (slopes[0] + slopes[1]) * one.residuals[k]"),
"common-any":("src/cleverly/inference/_hidden.py","common = ~node.active | (","common = np.ones_like(known) | ("),
"raw-order-natural":("src/cleverly/inference/_hidden.py","            (raw, None),\n            (-prediction[:, a], 0),","            (-prediction[:, a], 0),"),
"mixture-weight":("src/cleverly/inference/influence.py","bound = sum(w * w * p._hidden for","bound = sum(w * p._hidden for"),
"median-cov":("src/cleverly/inference/results.py","[part._split_variance for part in parts])\n        return np.array([[","[part.variance for part in parts])\n        return np.array([["),
"withhold-hide":("src/cleverly/sensitivity/missingness.py","hide = tilted._withheld_tilt","hide = False"),
"med-record-k":("src/cleverly/estimators/_mediation_targeting.py","_block_record(weights, outcome, h_y, view.b[rows, index, level], b_tilde_obs)","_block_record(weights, outcome, h_y, view.b[rows, index, level], view.b[rows, index, level])"),
}
for k,(f,a,b) in M.items():
    s=open(f).read()
    if s.count(a)!=1: print(k,"pattern",s.count(a));continue
    try:
        open(f,"w").write(s.replace(a,b))
        o=subprocess.run([sys.executable,"-m","pytest","-q","-n","4","-p","no:cacheprovider","--disable-warnings","--tb=no","tests/unit/test_policy_ratio_interval.py"],capture_output=True,text=True).stdout
        print(k,o.strip().splitlines()[-1],flush=True)
    finally: open(f,"w").write(s)
