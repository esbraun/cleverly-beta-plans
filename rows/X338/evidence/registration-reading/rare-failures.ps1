# Read only local history, from the common parent of both repositories.
$env:GIT_NO_LAZY_FETCH='1'
$env:GIT_ALLOW_PROTOCOL=''
git -C plans rev-parse HEAD
git -C tmle rev-parse HEAD
git -C plans log -12 --format='%h %aI %cI %s' -- rows/X338
git -C plans log -1 --format='%h %aI %cI %s' -- guide/cautions.md
git -C tmle show -s --format='%h %aI %cI %s' 064885c8 ba043e62 e65b4856 c9745dea 6e993454 a660306b
git -C tmle diff --name-only 6e993454 HEAD -- tests/canonical/msm_cumulative_bound
git -C tmle show c9745dea -- docs/development/method-benchmarking.md
git -C tmle show a660306b -- docs/technical-reference/msm-projections.md
git -C plans diff bd351c08 637c460f -- rows/X338/plan.md
git -C plans show 2cbfd6c2:rows/X338/rare-failures.md
git -C plans diff 0299c979 2cbfd6c2 -- rows/X338/run_shard.py
git -C plans diff 2cbfd6c2 510ef02e -- rows/X338/run_shard.py rows/X338/rare-failures.md
git -C plans diff 510ef02e 631e01b0 -- rows/X338/run_shard.py rows/X338/rare-failures.md
git -C plans diff 631e01b0 512970c4 -- rows/X338/plan.md
Get-Content plans/rows/X338/rare-failures.md
Select-String -Path tmle/tests/canonical/msm_cumulative_bound/run.log -Pattern 'started|finished'
@('71f85742:rows/X338/run_shard.py','2cbfd6c2:rows/X338/run_shard.py') | git -C plans cat-file --batch-check
@('e65b4856:docs/technical-reference/method-evidence/msm-cumulative-bound.md',
'e65b4856:tests/unit/test_method_evidence.py','e65b4856:tests/studies/evidence/document.py',
'e65b4856:tests/studies/evidence/descriptions.py','e65b4856:tests/canonical/recorded-before.md',
'e65b4856:src/cleverly/_support_families/_exempt.py','e65b4856:docs/technical-reference/method-evidence/working-model-few-events.md',
'a660306b^:docs/technical-reference/method-evidence/validation-grid.md') | git -C tmle cat-file --batch-check
