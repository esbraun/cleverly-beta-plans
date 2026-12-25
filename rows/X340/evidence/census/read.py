import sys,json,glob,pandas as pd
d=sys.argv[1]
for f in sorted(glob.glob(d+"/*.json")):
    I=json.load(open(f)); 
    D=pd.read_parquet(f[:-4]+"parquet")
    on=D[D["mode"]!="off"]
    c=on[on["share"]>0]
    lost=c[(c.new==True)&(c.status!="truncated_cumulative_plugin")]; gain=c[(c.new==False)&(c.status=="truncated_cumulative_plugin")]; unk=c[c.new.isna()]
    print(f"{I['slug']:48s} s{I['sec']:.0f} calls {I['calls']} off {I['off']} on {len(on)} clip {len(c)} lost {len(lost)} shown-now {len(gain)} unk {len(unk)} {'NOSEAM' if not I['loops'] else ''} {'TRUNC' if I['trunc'] else ''} {'' if I.get('done') else 'UNDONE'} {I['errors'][:1] if I['errors'] else ''}"[:330])
