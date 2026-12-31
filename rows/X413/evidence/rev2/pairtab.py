"""Tables of paired.py: coverage of the rule's silent draws, by effective clusters nominal J. python pairtab.py <seed> <J ...>"""
import pandas as pd,sys
o=pd.concat([pd.read_csv(f"paired-{sys.argv[1]}-{j}.csv.gz") for j in sys.argv[2:]]); o=o[(o.kind!="lost")&o.cover.notna()]; o["f"]=(o.half<12)|(o.reach>.6)
g=o.groupby(["J","size","kind","design","est"]).apply(lambda d:pd.Series(dict(n=len(d),cover=d.cover.mean(),fire=d.f.mean(),silent=(~d.f).sum(),cs=d.cover[~d.f].mean(),miss=((d.cover==0)&~d.f).mean())),include_groups=False).reset_index()
for (J,z,k),d in g.groupby(["J","size","kind"]):
    q=d[d.silent>=50]; print(J,z,k,"cells",len(d),"with 50+ silent",len(q),"pooled silent",round((q.cs*q.silent).sum()/max(q.silent.sum(),1),3),"lowest",q.cs.min().round(3) if len(q) else "", "cells silent<.90:",(q.cs<.9).sum(),"max joint miss",d.miss.max().round(3))
