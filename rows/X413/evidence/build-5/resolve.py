from pathlib import Path
import re,sys
for file in sys.argv[1:]:
    p=Path(file)
    def join(m):
        a,b=m.groups()
        if 'idx = np.arange' in a: a=a[:a.rindex('            if (')]
        if '_contrast=estimate' in a: a=a[:a.index('                        _contrast')]
        if 'return policy_contrast' in a:
            a=a[:a.index('    return policy_contrast')]
            b=b[b.index('    result = policy_contrast'):]
        if 'guards=' in a: return b[:b.index('        guards=')]+a[a.index('        guards='):]
        return a+b
    p.write_text(re.sub(r'^<<<<<<< HEAD\n(.*?)^=======\n(.*?)^>>>>>>> .*?\n',join,p.read_text(),flags=re.M|re.S))
