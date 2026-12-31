from pathlib import Path
ev=Path(__file__).parent
def rows(name):return {l.split()[0]:l for l in (ev/name).read_text().splitlines()}
for src,dst in [('matrix-base.txt','matrix-build.txt'),('base.txt','build.txt')]:
 a=rows(src);b=rows(dst)
 assert a.keys()==b.keys()
 differences={k for k in a if a[k]!=b[k]}
 print(src,len(a),'identical',len(a)-len(differences),'changed',sorted(differences))
 if src.startswith('matrix'):
    assert differences=={'pooled_est','residual'}|{f'width-{i}-{k}' for i in range(3) for k in (5,20)}
    for k in differences-{'residual'}:
        assert a[k].split()[1:3]==b[k].split()[1:3]
        assert 'supported' in a[k] and 'experimental' in b[k]
    assert '0.05353263055081359' in b['residual']
 else:
    assert differences=={'trial','declared','estimated','qr_guard','pooled_guard','default-False-True','default-False-False'}
    for k in ['trial','estimated','default-False-False']:
        assert a[k].split(') ')[1]==b[k].split(') ')[1]
    for key in ['qr','pooled']:
        assert b[key+'_guard'].split(') ')[1]==a[key+'_empty'].split(') ')[1]
print('No registered moves')
