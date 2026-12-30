from base import *
src=source("weight0").split("for rule in")[0]
exec(src.replace("    q=Stochastic",'''    if rule!="original":
        pos=np.flatnonzero((w==0)&(a==1))
        d["A"][pos[1:]]=0
        if rule=="zero": d["wt"][pos[0]]=0
        if rule=="empty": d["A"][pos[0]]=0
    q=Stochastic''').replace(".5,0.",".5,0. if rule=='original' else .05"))
for rule in ["original","one","zero","empty"]:
    for kind in ["ship","new"]:
        try: print(rule,kind,go(kind,rule)[:2],P.INFO[:2])
        except Exception as err: print(rule,kind,type(err).__name__,str(err)[:130])
