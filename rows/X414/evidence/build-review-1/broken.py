import runpy; pages=runpy.run_path('pages.py')['pages']
import re
n=0
for f,v in pages.items():
    for p in v:
        bad=re.findall(r"\([^()]{0,160}\. [A-Z][^()]{0,80}\)?",p)
        bad+=[m for m in re.findall(r"(?:^|\. )(?:[A-Z][a-z_]+(?:_[a-z]+|=|\[)[^ ]* ?[^ ]*)",p)]
        bad+=re.findall(r"i\.i\.d\. [A-Z]\w+",p)
        bad+=re.findall(r"\. (?:Stratified-|In-sample-|Mtp-|Snmm-|Hazard-)[a-z-]+",p)
        for b in bad: n+=1; print(f,"|",b[:170])
print(n)
for f,v in pages.items():
    for p in v:
        if re.search(r"pending",p): print("PENDING",f,p[:400])
