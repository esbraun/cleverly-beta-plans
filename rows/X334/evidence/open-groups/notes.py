import hashlib
from pathlib import Path
from tests.canonical.recorded_before import LEDGER,MARKER,dated
from tests.canonical.reruns_pending import pending,section
from tests.studies.evidence.registry import registered
S='long-horizon-categorical-ltmle long-horizon-ltmle long-horizon-sdr longitudinal-incremental-dropout longitudinal-mtp longitudinal-repeated-ipsi longitudinal-sdr mtp-boundaries stochastic-categorical-ltmle vector-mtp'.split()
import textwrap
names={r.slug:r for r in registered()}
lines=LEDGER.read_text(encoding='utf8').splitlines()
change='X334 adjusts intervals for differences between means that share observations or have correlation above .3.'
move='Contrast limits, standard errors and coverage can change.'
note='The draws behind every gate that this could turn were refitted, and no verdict changed.'
link='https://github.com/esbraun/cleverly-tmle/blob/main/tests/canonical/recorded-before.md'
for s in S:
    r=names[s];key=r.artifacts.name;page=Path(r.document);assert key not in pending()
    dig=hashlib.sha256((r.artifacts/'manifest.json').read_bytes()).hexdigest()
    i=next((i for i,l in enumerate(lines) if l.startswith(f'| `{key}` |')),None)
    if i is None: lines.append(f'| `{key}` | `{dig}` | `{page.name}#{r.anchor}` | {change} | {move} | {note} |')
    else:
        assert dig in lines[i]; f=lines[i].split(' | ');assert len(f)==6
        f[3]+='. '+change;f[4]+='. '+move;f[5]=f[5].removesuffix(' |')+'. '+note+' |';lines[i]=' | '.join(f)
    a,b=section(page,r.anchor);doc=page.read_text(encoding='utf8').splitlines()
    loc=next((j for j in range(a+1,b) if doc[j].startswith(MARKER)),None)
    print(s,i,a,loc)
    if loc is None: doc[a+1:a+1]=['']+textwrap.wrap(f'**Recorded before** [X334]({link}). {change} {move} {note}',99,break_long_words=False,break_on_hyphens=False)
    else:
        j=loc
        while doc[j].strip():j+=1
        doc[j:j]=['']+textwrap.wrap(f'The recorded run also predates X334. {change} {move} {note}',99)
    page.write_text('\n'.join(doc)+'\n',encoding='utf8',newline='\n')
LEDGER.write_text('\n'.join(lines)+'\n',encoding='utf8',newline='\n')
