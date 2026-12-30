"""Compare the cited source spans to BASE from its read-only worktree."""
import os, subprocess
from pathlib import Path
files={
"inference/_projection_leverage":"1-43 429-443 513-536 815-891 916-960 963-1009 1215-1244 1263-1302 1508-1556 1559-1761 1764-1777 2160-2178",
"inference/influence":"973-989 1047-1104 1294 3617-3696 7206-7245",
"inference/cluster":"1374-1477 2518-2570",
"effect_curves":"2787-2889",
"longitudinal/msm":"911-928 1209-1268 1585-1599",
"longitudinal/hazard":"4788 6209",
"longitudinal/blip":"895",
"longitudinal/estimator":"7546-7555",
"inference/_silent_outcomes":"52-53 370",
"inference/results":"1216-1264 1651-1687",
"inference/_joint_reference":"314-355",
"estimators/_memory":"254-283 316-366 611-632 765-830"}
env=dict(os.environ,GIT_NO_LAZY_FETCH="1")
assert subprocess.check_output(["git","rev-parse","HEAD"]).decode().strip()=="fcae02df915bfdb07c1e94d8c87d6d709453331f"
for file,spans in files.items():
    name="src/cleverly/"+file+".py"
    old=subprocess.check_output(["git","show","3447345d:"+name],env=env).decode().splitlines()
    current=Path(name).read_text().splitlines()
    for span in spans.split():
        numbers=list(map(int,span.split("-")))
        i,j=numbers[0]-1,numbers[-1]
        matches=[k for k,v in enumerate(current) if v==old[i] and current[k:k+j-i]==old[i:j]]
        where=min(matches,key=lambda k:abs(k-i))
        print(file,span,where+1,where+j-i,"same text")
