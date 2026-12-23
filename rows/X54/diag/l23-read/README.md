# S-l2 and S-l3 pilot readings

Made by `python -m tests.studies.few_cluster_longitudinal_pilot s-l2 <pilot> --step <step> --output
DIR` at cleverly-tmle `d402d96f` from the 1,140 pilot keys on plans branches
`claude/x54-l23-pilot-a`, `-b`, `-c` (`rows/X54/diag/l23-pilot-auto/s-l2`) and the 380 step keys on
`claude/x54-l2-step-a`, `-b` (`rows/X54/diag/l23-step/s-l2`). `s-l3/` is made by the same command with `s-l3` at `8addf6fb` from the 1,140 keys on
`claude/x54-l23-pilot-d` to `-h` and the 209 step keys on `claude/x54-l3-step-a`, `-b`. The larger tables
(`pilot-cells.csv.gz`, `pilot-withheld.csv`, `pilot-lost.csv`, `pilot-follow.csv`) are not kept
here; the command makes them again in about three minutes. `scripts/price_deferral.py` prices plan
5.8's deferral.
