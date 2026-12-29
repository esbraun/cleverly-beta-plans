"""Package fits of two laws of the challenge: label, and whether an interval is shown. flag_challenge_labels.py LAW START N OUT.csv, from the root of the build"""
import sys,warnings;warnings.filterwarnings("ignore")
sys.path[:0]=[".",str(__import__("pathlib").Path(__file__).parent)]
import flag_cells as fc,pandas as pd
L=dict(c0=(2000,[.05,.02],[.9,.15],[.3,.15],[.2,.2,.15,.5]),c1=(1000,[.1,.03],[.9,.18],[.3,.18],[.2,.2,.15,.5]))
k=sys.argv[1];n,*law=L[k];fc.LAWS[k]=law
rows=[];r=int(sys.argv[2])
while len(rows)<int(sys.argv[3]):
    try: rows+=fc.one(k,r,n)
    except Exception as e: rows.append(dict(cell=k,label=type(e).__name__))
    r+=1
pd.DataFrame(rows).to_csv(f"{sys.argv[4]}",index=False)
