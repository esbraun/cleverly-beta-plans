"""Design review 2: the ATT read's stream [18, 8, root, rep] against the registered and 5/6/7 keys."""
import numpy as np
from tests.studies import sparse_arm_support as s

print(np.random.SeedSequence([5, 7]).generate_state(2), np.random.SeedSequence([5, 7, 0, 0]).generate_state(2))
roots = {c.name: s.seed_root(c.name) for c in s.CELLS}
print("min root", min(roots.values()), "root in (0,5,6,7,8,18):", any(r in (0, 5, 6, 7, 8, 18) for r in roots.values()))
cells = [*s.ATT_POOL, *s.RULE3_CELLS]
key = lambda e: tuple(np.random.SeedSequence(e).generate_state(4))
fresh = {key([18, 8, s.seed_root(c), r]) for c in cells for r in range(2400)}
reg = {key([s.seed_root(c.name), r]) for c in s.CELLS for r in range(c.R)}
old = {key([18, b, s.seed_root(c), r]) for b in (5, 6, 7) for c in cells for r in range(2400)}
print(len(fresh), len(fresh & reg), len(fresh & old))
