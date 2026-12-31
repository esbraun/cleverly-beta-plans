from common import *
import ast
def run():
    a,b=[(here/("matrix-"+t+".txt")).read_text().splitlines() for t in ("before","tmle")]
    hashes=lambda rows:[x for x in rows if x.startswith("positive ")]
    assert hashes(a)==hashes(b) and len(hashes(a))==36
    print("36 pairs, identical SHA-256 for protocol 5 estimate, cell and reported-value snapshots")
    states=[x for x in b if x.startswith("state ")]
    assert len(states)==36 and all(" same first " in x and x.endswith(" same") for x in states)
    diffs=[ast.literal_eval(x[x.index("["):]) for x in b if x.startswith("max abs")]
    print("deletion pairs",len(diffs),"states and cut counts agree, largest absolute differences (psi SE node variance lower upper)",list(map(max,zip(*diffs))))
    print("endpoint checks")
    for i,line in enumerate(b):
        if " none 1 " in line or " full 1 " in line: print(line,b[i+1])
save("verify",run)
