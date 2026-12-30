"""Save the check summaries, without workspace paths or the thousands of progress marks."""
from pathlib import Path
import re
dest=Path(__file__).resolve().parent
logs=Path('../tmp')
summary=[]
for name in ['static','near','done','old','repair','final-mypy','docs2']:
    text=(logs/(name+'.log')).read_text(encoding='utf8',errors='replace')
    lines=text.splitlines()
    summary.append(name+' '+lines[-1])
    if name=='docs2':
        (dest/'docs.txt').write_text('\n'.join(lines[1:])+'\n',newline='\n')
    for line in lines:
        if line.startswith(('FAILED ','XFAIL ','SKIPPED ')):
            summary.append(line.replace('\\','/'))
        if 'FileNotFoundError:' in line:
            path=line.replace('\\\\','/').replace('\\','/').split('tests/canonical/')[1].split()[0].rstrip("'")
            summary.append('absent tests/canonical/'+path)
    if "CompletedProcess(args=['bash'" in text:
        summary.append('bash failures '+str(text.count("CompletedProcess(args=['bash'")))
(dest/'checks.txt').write_text('\n'.join(summary)+'\n',newline='\n')
for p in dest.iterdir():
    if not p.is_file(): continue
    text=p.read_text(encoding='utf8')
    assert not re.search(r'[A-Za-z]:[\\/](Users|Python)',text,re.I),p
    assert p.stat().st_size<1000000,p
    if b'\r' in p.read_bytes():p.write_text(text,newline='\n')
print('checked',len(list(dest.iterdir())),'files')
