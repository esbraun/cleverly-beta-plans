"""Project five rows except on the grid. Charge setup time again with every pair of draws."""

from pathlib import Path

from scipy.stats import binom

hours = extension = 0
for line in Path(__file__).with_name("smoke.txt").read_text().splitlines():
    part,law,rows,cpu,_ = line.split()
    n = 1 if part=="A" else {"opposite":20,"outside30":10,"outside40":10,"dr":10}.get(law,60)
    factor = 2000 if part=="A" else 200
    h = n * factor * float(cpu) * (1 if law=="grid" else 5/int(rows)) / 3600
    hours += h
    if part=="B" and n==60 and law!="weak":
        extension += h
    print(part,law,round(h,2))
print("Initial, possible extra",round(hours,2),round(extension,2))
for p in (.5,.75,.8,.9):
    print("B",p,binom.sf(47,60,p)+sum(binom.pmf(i,60,p)*binom.sf(95-i,60,p) for i in range(42,48)))
for p in (.03,.05,.1,.2):
    q = binom.cdf(6,60,p)
    print("C",p,q,q**7)
