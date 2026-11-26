import json,sys
for f in sys.argv[1:]:
    r=json.load(open(f));print(f, {k:v for k,v in r.items() if k not in('stages','estimates')})
    tp=[s for s in r['stages'] if s['stage']=='target_pair']
    for s in r['stages']:
        if s['stage']!='target_pair': print('  ',{k:(round(v,2) if isinstance(v,float) else v) for k,v in s.items()})
    if tp and 'peak_above_start_mib' in tp[0]: print('   target_pair max peak', round(max(s['peak_above_start_mib'] for s in tp),1), 'n',len(tp))
