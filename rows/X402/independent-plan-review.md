# X402 independent plan review

Scripts and outputs: [independent-review](independent-review/). The report calls that folder `scratch`.

**Verdict — stop**

1 blocker · 0 major · 0 minor

### Blocker — Limit 3 closes the row

Section 2a, point 4 (`plan.md:102–117`, `limits.md:3–4,11,17`). High confidence.

The 900-row clustered cell was gated in advance. Mean width relative to today was **1.0309 against a maximum of 1.03**. The 8,000 later fits confirmed the miss at 1.0312. They support correcting today's low variance, but the rule allowed no exception for that benefit.

Even at the cap, uniformly scaling today's standard errors with unchanged critical values would give a mean variance ratio of 0.994, close to G's reported 0.996. This calculation cannot establish coverage or show that exceeding the cap was necessary.

**Smallest fix** — Close X402 with a note recording the miss and leave intervals unchanged. Any future trade-off between width and coverage needs a prospective rule.

### Arithmetic check

`check.py` uses the reported numbers from `plan.md:112–113`. No random draws are needed.

```python
for width, se in [(1.0309, .0003), (1.0312, .0001)]:
    print(f"excess {width-1.03:.4f}, MCSEs {(width-1.03)/se:.1f}")
for scale in [1.03, 1.0312, .937**-.5]:
    print(f"scale {scale:.6f}, variance ratio {.937*scale**2:.6f}")
```

```text
excess 0.0009, MCSEs 3.0
excess 0.0012, MCSEs 12.0
scale 1.030000, variance ratio 0.994063
scale 1.031200, variance ratio 0.996381
scale 1.033071, variance ratio 1.000000
```

**No finding** on disclosure. The plan clearly separates the original test from the follow-up. I checked the decision against the reported summaries. I stopped at that gate without verifying individual draws, library routes, theory, tests or studies.

**Commands and tools used** — PowerShell (`git rev-parse HEAD` in both worktrees, `Get-Content`, `ForEach-Object`, `Select-Object`, `Resolve-Path`, `[IO.File]::WriteAllText`, `[IO.File]::ReadAllText`) and Python (`env/Scripts/python.exe scratch/check.py`).
