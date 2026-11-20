from tests.studies import continuous_survival_concrete as p
from tests.studies import continuous_survival as reg
from tests.studies.evidence.seeds import replicate_seed, stream_seed
import tests.studies.continuous_survival_pilot as pil
S = p.STUDY
mine = [p.sample_seed(c, r) for c in p.CELLS for r in range(500)]
grp = [p.group_seed(r) for r in range(500)]
print("distinct samples", len(set(mine)), "groups", len(set(grp)), "sample∩group", len(set(mine)&set(grp)))
others = set()
for sc in S.scenarios:
    for r in range(3000):
        others.add(replicate_seed(S, sc, r))
print("registered scenarios", list(S.scenarios), "seed", S.seed, "resampling", S.resampling_seed)
print("collide with registered replicate seeds:", len(set(mine) & others), len(set(grp)&others))
print("collide with study seed:", S.seed in mine, getattr(S,'resampling_seed',None) in mine)
import inspect; print([n for n in dir(pil) if 'SEED' in n.upper()])
