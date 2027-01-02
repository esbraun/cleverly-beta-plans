from pathlib import Path
from collections import Counter
import re, subprocess
files=subprocess.check_output(['git','-C','tmle','diff','--name-only'],text=True).splitlines()
def blocks(t):
    return re.findall(r"(?ms)^(`{3,})[^\n]*\n(.*?)^\1 *$",t)
def links(t):
    return set(re.findall(r'\]\(([^ )\n]+)',t))
def displays(t):
    return re.findall(r'(?s)\$\$.*?\$\$',t)
def nums(t):
    return set(re.findall(r'(?<![\w.])\d+(?:[.,]\d+)*(?![\w])',t))
total=0
for f in files:
    a,b=[(Path(d)/f).read_text() for d in ('base','tmle')]
    total+=len(blocks(a))
    for k,fn in [('code',blocks),('math',displays)]:
        if fn(a)!=fn(b):print(f,k,'changed')
    for lost in sorted(links(a)-links(b)):print(f,'link',lost)
    if nums(a)-nums(b):print(f,'numbers',sorted(nums(a)-nums(b)))
print(len(files),'files',total,'fenced blocks')
old=re.compile(r'\b(?:experimental|supported|support(?:_reason|_evidence|_limits)?|OutcomeTailWarning)\b',re.I)
for f in files:
    s=(Path('tmle')/f).read_text()
    for _,body in blocks(s):
        if old.search(body):print(f,'inspect block at',s[:s.index(body)].count('\n')+1)
