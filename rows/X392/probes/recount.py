"""Aggregate prior saved counts without simulating."""
import ast,re
from pathlib import Path
from collections import Counter
def lines(key):
    return Path(__file__).with_name(key+".txt").read_text().splitlines()
def counts(s):
    return ast.literal_eval(re.search(r"{.*?}",s).group())
a=counts(lines("ordinary")[-1])
print("ordinary",sum(a.values()),sum(v for k,v in a.items() if k[1]))
for name in ["ordinary","scope 40","random 120"]:
    c=Counter()
    for line in lines("paired"):
        if line.startswith(name): c.update(counts(line))
    print(name,c)
c=Counter()
for line in lines("events"):
    if "Counter" in line:c.update(counts(line))
print("events",c)
