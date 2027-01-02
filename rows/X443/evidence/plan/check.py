from pathlib import Path
here=Path(__file__).parent
for tag in ("","paths-"):
    def lines(name):
        return (here/(tag+name+".txt")).read_text().splitlines()
    old,new=lines("base"),lines("trial")
    assert len(old)==len(new)
    for x,y in zip(old,new):
        if x!=y:
            assert "1e-150" in x or "1e-90" in x
            assert "influence_curve" in y and ("constant_" in x or (x.endswith(" inf") and y.startswith(x[:-3])))
    print(tag or "attack",len(old),"lines",sum(x!=y for x,y in zip(old,new)),"changed, only extreme units")
