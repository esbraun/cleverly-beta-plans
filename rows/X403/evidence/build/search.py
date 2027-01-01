from pathlib import Path
import subprocess,re
units=Path("tests/unit")
changed=set(subprocess.check_output(["git","diff","--name-only","HEAD","--","tests/unit"],text=True).splitlines())
files={}
for p in units.glob("test*.py"):
 s=p.read_text()
 hits=len(re.findall(r'\.repeats\b|\.node_fits?\b|_repeats\b',s))
 score=1000*(str(p) in changed)+hits+100*int('memory_guard' in p.stem or 'reviewed functions' in s or 'REVIEWED_FUNCTIONS' in s)
 if score or re.search(r'TMLEResult|LongitudinalResult|BlipProjection|StructuralNestedMean|RieszResult|TMLE\(|SDR\(|IPSI\(|repeats=',s):files[p]=score
for i,p in enumerate(sorted(files,key=lambda p:-files[p])):
 print(files[p],p)
