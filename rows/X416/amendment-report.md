# X416 amendment

**Ready for independent reading. No Google run is needed.** Rev 2 is 135 lines. No build, study draw, label work or push. Only the two files below changed.

- B1 confirmed. Counting all losses as withheld gives 4% against 2%.
- M1 confirmed. Renaming one host invalidated both shards. Stable slots merged 4/4.
- M2 confirmed. The shown size upper limit was .111483 against .08.
- M3 confirmed. One loss in four became fatal alone. Both stops move to merge.
- M4 confirmed. Five invalid flags became ones. The plan names the affected test and adds refusal coverage.
- M5 confirmed. Waves took 9.33 versus 0.63 seconds and 16.84 versus 10.70 seconds with two joblib threads.
- m1 confirmed. One shown miss in 1000 passed a raw ceiling. Declare the minimum shown.
- m2 partly confirmed. Preserve hidden coverage separately and distinguish counts of earlier attempts.
- m3 confirmed for portability. The saved gate reconstruction gave 3301 bytes versus 3300 recorded on Windows.
- m4 confirmed. Line 862 maps longitudinal laws. The plan names the study area.
- m5 confirmed. Both boolean types passed. Near-one, text and pandas NA failed strict validation.

## X405 and X416

N counts successful fits, W withheld, H shown events and k losses. Limits are two-sided 99% Clopper–Pearson unless marked raw. Size and availability illustrate the shared rule without adding gates to X405.

| Case | N,W,H,k | Both readings |
|---|---|---|
| Floor ≥.92 | 7992,8,7415,8 | low 7415/7992 .920025 → 7415/8000 .919058 fails |
| Ceiling <.92 | 7992,8,7281,8 | high 7281/7984 .919932 → 7289/7992 .920013 fails |
| Size ≤.08 | 2000,600,126,0 | high 126/2000 .078315 → 126/1400 .111483 fails |
| Withheld ≤.02 | 980,20,–,20 | raw 20/980 → 40/1000 fails |
| One lost | 99,0,90,1 | floor 90/100, shown ceiling 91/100, withheld max 1/100 |
| One withheld | 100,1,90,0 | floor 90/100, shown ceiling 90/99, withheld 1/100 |

X416 will extract binary_pairs in evidence/inference.py after X405 and switch both readings to it. The two coverage examples agreed across 45 completions and the original nine splits each. A further size check found that skipping one missing rejection turns .080514 into .079965. Explicit withholding gives .080004526, still red.

## Checks and limits

No codex/x405 branch was present. I used X405 rev 2 and its review. Missing property-replicates.parquet for working_model_few_events and snmm_few_rows prevented recounting 51,994 and 30,006 rows. Missing X353 property-replicates.parquet and X395 rows.parquet prevented full byte replays. I did not repeat the full historical screen, the 149-test run or the four-worker benchmark. The timing check used sleeps. The cross-platform comparison cannot isolate the cause of the byte difference.

Network destinations were github.com for the two requested clones and PyPI with files.pythonhosted.org for locked packages.

| Command or check | Last line or result |
|---|---|
| date -u at start | Fri Jan 1 19:07:35 UTC 2027 |
| git clone --filter=blob:none --no-checkout for both repositories | Cloning into 'plans'... |
| git sparse-checkout set --no-cone --stdin and git checkout --detach with supplied patterns and revisions | tmle ab7b9df6, plans aaed9adb |
| uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project | + wcwidth==0.9.4 |
| python import check | cleverly loaded from checkout src |
| python check.py adapted from independent-plan-review/check.py | raw ceiling (None, (0, 1)) |
| python extra.py after removing redundant bytes encoding | line 862 datasets/longitudinal.py |
| python bounds.py | 12250 passed, last upper .918455 |
| python cross.py | 45 completions per case, last upper .11227541714590952 |
| python gap.py | skipped sum 129 of 2000, upper .07996485576692669 |
| git diff --check and git status --short | clean diff check, library unchanged |
| date -u at end | Fri Jan 1 19:15:20 UTC 2027 |

