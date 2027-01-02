import subprocess,re,ast,glob,collections,difflib
def sh(*a): return subprocess.run(["git",*a],capture_output=True,text=True).stdout
d=sh("show","2c1ede96","--","docs")
pages=collections.defaultdict(list); cur=None; buf=[]
def flush():
    global buf
    t=" ".join(" ".join(buf).split())
    if t and not t.startswith("## "): pages[cur].append(t)
    buf=[]
for l in d.splitlines():
    if l.startswith("+++ "): flush(); cur=l[6:].split("/")[-1]
    elif l.startswith("+") :
        if l[1:].strip(): buf.append(l[1:])
        else: flush()
    else: flush() if buf else None
flush()
from pathlib import Path
D=Path("docs/technical-reference/method-evidence")
C=Path("tests/canonical")
items={i:(f,t) for i,(f,t) in enumerate(((f,t) for f,v in pages.items() for t in v),1)}
if __name__=="__main__":
 for i,(f,t) in items.items():
    if t==pages[f][0]: print('@',f[:-3])
    print(i,t)
import csv
folder=Path(__file__).parent
orig={f:(Path('../base')/D/f).read_text() for f in pages}
def split(f):
 a,b=orig[f].split("## Scope of the checks\n",1)
 b,c=re.split(r'(?=^## )',b,1,flags=re.M) if re.search('^## ',b,re.M) else (b,'')
 return a,b.strip().split('\n\n'),c
p={}
for f in pages:
 if f=='red-cells.md':continue
 a,b,c=split(f)
 assert len(b)==len(pages[f]),(f,len(b),len(pages[f]))
 for i,t in zip([i for i,(g,_) in items.items() if g==f],b):p[i]=' '.join(t.split())
def studies(f):
 return list(dict.fromkeys(re.findall(r"^\| `(\w+)` .*?`"+re.escape(f)+r"#", (C/"recorded-before.md").read_text(),re.M)+re.findall(r'tests/canonical/([a-zA-Z0-9_-]+)/',orig[f])))
lookup=studies
def studies(f):
 other={'adaptive-iptw':['adaptive_iptw_pairing'],'clustered-site-composition':['clustered_site_composition'],'mtp-policy-variance':['mtp_policy_variance'],'outcome-adaptive-multi-arm-c-tmle':['multi_arm_ctmle3_oat'],'ordinary-multi-arm-tmle':['multi_arm_tmle3'],'cross-fitted-end-of-study-longitudinal-tmle':['full_refit_bootstrap'],'long-horizon-categorical-longitudinal-tmle':['full_refit_bootstrap'],'red-cells':['adaptive_tmle_selective']}
 return [x for x in lookup(f)+other.get(f[:-3],[]) if x not in ('txshift','lmtp_9996b04','asymmetric-refit','sparse_arm_support')] if f!='red-cells.md' else other['red-cells']
