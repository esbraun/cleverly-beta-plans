import json,glob
for f in sorted(glob.glob('out-*.jsonl')):
    st=[json.loads(l) for l in open(f) if l.startswith('{')]
    wp=[s for s in st if s.get('stage')=='walk_prediction']
    if not wp: print(f,'incomplete'); continue
    b=wp[0]['vmrss']; ph=wp[0]['phases']
    ps=[s for s in st if s.get('stage')=='pass']
    pk=[(s['peak_since_last']-b)/1e9 for s in ps]
    fin=[s for s in st if s.get('final')]
    print(f.ljust(24),'wall %.0f'%fin[0]['wall'] if fin else '', 'walk %.3f off %.3f'%(ph['walk']/1e9,ph['off_grid']/1e9),['%.3f'%x for x in pk],'final ratio %.3f'%(pk[-1]*1e9/ph['off_grid']), 'hash',fin[0]['hash'][:10] if fin else '')
