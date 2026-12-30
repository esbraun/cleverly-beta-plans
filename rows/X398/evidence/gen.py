"""Write the ledger rows and page notes. Run from the cleverly-tmle checkout."""
import hashlib,json,math,re,sys,textwrap
from pathlib import Path
sys.path.insert(0,'.')
from tests.canonical.reruns_pending import section
L=Path('tests/canonical/recorded-before.md'); PG=Path('docs/technical-reference/method-evidence')
reg=json.load(open('/tmp/x337p/reg.json')); st={r['study']:r for r in map(json.loads,open('/tmp/x337p/stat.jsonl'))}
special=json.load(open('/tmp/x337p/special.json')) if Path('/tmp/x337p/special.json').exists() else {}
CH='X337, the outcome floor that targeting resolves from the outcome (`submodel_alpha="auto"`)'
MV='for X337, estimates, standard errors, interval limits and coverage, where a prediction starts near an end of the outcome range'
def up(x,unit='standard errors'):
    if x==0: return None
    if x<1e-4: return 'less than 0.0001 '+unit
    d=4 if x<.01 else 3 if x<.1 else 2
    return f'at most {math.ceil(x*10**d-1e-9)/10**d:.{d}f} {unit}'
def pct(x):
    x*=100
    return 'less than 0.01 percent' if x<.01 else f'at most {math.ceil(x*100-1e-9)/100:.2f} percent'
def text(s,r):
    if s in special: return special[s]
    n=r['draws']-r['ord']; assert r['flips']==0 and r['withheld']==0 and r['ord'],(s,r)
    lead=(f"a paired reading of {r['draws']:,} committed draws at both versions, {r['ord']:,} ordinary ones and {n} chosen because "
          f"they may come near the floor, moves ")
    if r['moved_ord']==0: return lead+f"{r['moved']} of the chosen ones and no ordinary one, shifts an estimate by {up(r['maxz'])}, and changes the coverage of no interval"
    return lead+f"{r['moved']} of them, shifts an estimate by {up(r['maxz'])} and a cell's average standard error by {pct(r['mean_se'])}, and changes the coverage of no interval"
def wrap(t): return '\n'.join(textwrap.wrap(t,100,break_long_words=False,break_on_hyphens=False))
FL='[outcome floor](../point-treatment-tmle.md#the-outcome-floor)'
LG='The [recorded-before ledger](https://github.com/esbraun/cleverly-tmle/blob/main/tests/canonical/recorded-before.md) identifies the recorded run.'
lines=L.read_text().split('\n'); idx={m.group(1):i for i,l in enumerate(lines) if (m:=re.match(r'\| `([^`]+)` \| `',l))}
new=[]
for s,r in st.items():
    if s=='few-cluster-point-estimands': continue
    d,doc,anc,_=reg[s]; t=text(s,r); p=PG/doc
    pt=t[0].upper()+t[1:]
    if d in idx:
        c=[x.strip() for x in lines[idx[d]].strip().strip('|').split(' | ')]; assert len(c)==6 and 'X337' not in c[3]
        c[3]+='; '+CH; c[4]+='; '+MV; c[5]+='; for X337, '+t; c[0]=c[0].strip(); lines[idx[d]]='| '+' | '.join(x.strip() for x in c)+' |'
    else:
        sha=hashlib.sha256(Path(f'tests/canonical/{d}/manifest.json').read_bytes()).hexdigest()
        new.append((d,f'| `{d}` | `{sha}` | `{doc}#{anc}` | {CH} | {MV[10:]} | {t} |'))
    b=p.read_text().split('\n'); a,z=section(p,anc)
    note=next((i for i in range(a,z) if b[i].startswith('**Recorded before')),None)
    if note is None:
        assert d not in idx,d
        b[a+1:a+1]=['']+wrap(f'**Recorded before** the {FL} that targeting resolves from the outcome (X337). {pt}, so the result stands. {LG}').split('\n')
    else:
        e=next(i for i in range(note,z+1) if not b[i].strip())
        b[e:e]=['']+wrap(f'The recorded run also predates the {FL} that targeting resolves from the outcome (X337). {pt}, so the result stands.').split('\n')
    p.write_text('\n'.join(b))
first=min(idx.values())
last=max(idx.values()); body=lines[first:last+1]
body+=[row for _,row in sorted(new)]
lines[first:last+1]=body; L.write_text('\n'.join(lines)); print(len(new),'new rows;',len(st)-1,'studies')
