# Repeat implementation and claims review, X317

Independent review of f1c6f3206b6..49a6ad30f01. I1 label distinctions and W12 citation fixed. One minor I2. Lines 418–421 and W12 in structural-dynamic-effects.md overstate numerical equality. The GLM witness uses deterministic learners. Frozen outer folds alone need not reproduce nuisance predictions because structural.py:2400–2415,2500ff plans different seeds. Single-partition keying holds. The user guide and multi-partition conditions pass.

## Remediation

| Finding | Action | Commit |
| --- | --- | --- |
| I2 | Adopted. Limit numerical equality to the deterministic GLM witness in both places. | d12d00c83ad |
