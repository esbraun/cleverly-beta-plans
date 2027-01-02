"""Combine reruns by kind. Preserve both logs for review."""
from collections import Counter
from pathlib import Path
import sys

def sections(name):
    result={}
    for line in Path(name).read_text().splitlines():
        if line.startswith('RUN '):
            key=line.split()[2]
            result[key]=[]
        else:result[key].append(line)
    return result

s=sections(sys.argv[1])
for k,lines in sections(sys.argv[2]).items():
    for token in ('BITS','VERDICT'):
        assert [v for v in s[k] if v.startswith(token)]==[v for v in lines if v.startswith(token)]
    s[k]=lines
counts=Counter(line.split()[0] for lines in s.values() for line in lines)
print(len(s),dict(counts))
assert len(s)==253 and counts['BITS']==699 and counts['REFUSAL']==21 and counts['VERDICT']==232
assert not set(counts)-{'BITS','READ','CALL','COUNTED','VERDICT','REFUSAL'}
gaps=set()
for k,lines in s.items():
    for line in lines:
        if not line.startswith('READ '):continue
        assert 'experimental' in line and 'supported' not in line,line
        assert k.startswith(('learned_rule','optimal_rule')) or k in {'learned_regimen','continuous_survival+bootstrap','study_continuous_survival_settings','atmle'},line
        gaps.add(k)
print('theory cases',len(gaps),*sorted(gaps))
assert sorted(l.replace('CALL ','') for v in s.values() for l in v if l.startswith('CALL '))==sorted(l.removesuffix(' IntervalCheck') for l in Path(sys.argv[3]).read_text().splitlines())
print('All suggested calls returned an IntervalCheck')
