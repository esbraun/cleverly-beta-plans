"""Verify every declared draw against the group labels, then write the fresh table."""
import csv
from collections import Counter
from pathlib import Path

here = Path(__file__).parent
before, after = (list(csv.DictReader((here/name).open())) for name in ("draws.csv","verified.csv"))
assert len(before)==len(after)==26*60
assert len({(r["case"],r["i"]) for r in after})==len(after)
for r,s in zip(before,after):
    assert all(r[k]==s[k] for k in r if k!="cpu")
    assert not s["error"]
    assert s["base"]==s["base_expected"]=="0"

with (here/"results.md").open("w",newline="\n",encoding="utf8") as out:
    def line(*args): print(*args,file=out,flush=True)
    line("# X385 working model probes")
    line()
    line("Each row has 60 fits on the [frozen list](models-declared.md). All completed. The target is the declared coefficient. A catch is a flag on a nonempty flat level in a declared group it reads. A wrong flag is one outside that set. Hits count the shipped interval containing the target. A flag can meet an existing refusal. The last two columns describe that price.")
    line()
    line("| case | flat | caught by original blocks | caught | missed | wrong | hits / shown today | hits / shown among flags | empty site |")
    line("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for case in dict.fromkeys(r["case"] for r in after):
        rows = [r for r in after if r["case"]==case]
        assert len(rows)==60
        def count(*cols):
            return sum(all(int(r[k]) for k in cols) for r in rows)
        flat = count("expected")
        initial = count("expected","initial")
        caught = count("expected","exact")
        wrong = count("exact")-caught
        assert caught==flat and not wrong
        assert flat or (count("hit")>=54 and count("shown")==60)
        line(f'| {case} | {flat} | {initial} | {caught} | {flat-caught} | {wrong} | '
             f'{count("hit")}/{count("shown")} | {count("exact","hit")}/{count("exact","shown")} | {count("empty")} |')
    line()
    line("The first block calculation uses the closing check's cutoffs. It misses small. The first exact pass also tested each read block in full. The final pass restricts it to nonzero loadings. The two exact passes agree on every declared draw and no unrelated base was flagged. The additional attack below distinguishes them. The seven smooth controls retain all 420 intervals, with 400 hits.")
    line()
    line("A one-person site has no interval to judge. A four-person site loses five shown intervals, all hits. The other refusals are already present. Status counts on these two sites follow.")
    for case in ("site1","site4"):
        line()
        line("- "+case+" has "+", ".join(f"{n} {status}" for status,n in
             sorted(Counter(r["status"] for r in after if r["case"]==case).items()))+".")
    line()
    line("The [added attack](attack_models.py) puts a rule at the centre of two static plans with opposite predictors. Static outcomes vary. Treated followers of the rule all cost zero. The difference of static means is −2.5. For predictors ±x independent of that outcome, the slope is −2.5 E[x] / (2 E[x²]), hence −1.25 for x = 1 and −1.25 × 12/13 for x uniform from .5 to 1.5. The middle plan has zero loading for this slope. Checking it anyway loses 60/60 intervals in each version, 56 covering in each. The [final masks](support.py) keep all 120 and flag all 120 intercepts. [Output](attack-models.out) also checks the partition by enumerating all splits of 100 small designs, the coefficient reads by ranks, link changes and a one-bit weight change.")
    line()
    line("For the [original table](repeat.out), read columns by their headings. The first test of tiny is itself the intercept. Its base flag is the target flag. The two additive stress variables share the Z slope and remain outside the guarantee. The additive smooth control above uses ordinary gamma costs and checks Z. These probes measure a decision on fitted samples. They do not certify coverage.")
    line()
    line("Reproduce from the workspace root with the library source and root on the import path, bytecode off and one numerical thread. Run repeat.py, fresh.py, attack_models.py and summarize.py. The archived draws.csv is the first pass, before deleting the unrestricted block test. To repeat that pass insert `yield group == b` immediately before the last yield in support.py and direct fresh.py to a new file. The final fresh.py resumes verified.csv by case and index. For iterated events its pseudo-outcome learner is linear because the classifier alone is refused at longitudinal/estimator.py:8765-8779. Both passes use those same settings.")
    line()
    line("Recorded fitting and mask CPU seconds, first and final pass, excluding imports, are",*(round(sum(float(r["cpu"]) for r in rows),2) for rows in (before,after)))
