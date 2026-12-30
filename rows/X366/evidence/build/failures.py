from pathlib import Path
import re
dest=Path(__file__).parent
logs=Path('../tmp')
def failed(name):
    lines=(logs/(name+'.log')).read_text(encoding='utf8',errors='replace').splitlines()
    ids=[re.sub('@[^ ]+$','',l[7:].split(' - ')[0]) for l in lines if l.startswith('FAILED ')]
    return sorted(ids)
if __name__=='__main__':
    wanted=sorted(t for t in failed('static')+failed('near') if 'test_weightless_fold.py' not in t)
    (dest/'base-cases.txt').write_text('\n'.join(wanted)+'\n',newline='\n')
    if (logs/'old.log').exists():
        print('same failed IDs',len(wanted),wanted==failed('old'))
        print(set(wanted)^set(failed('old')))
