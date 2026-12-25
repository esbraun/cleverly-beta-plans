# X316 first historical census attempt

On 2026-12-24 the operator ran the assignment from plans 2d8aef39508e,
base db5a9683934d, head 4332c5dfc772 and serial smoke 6719a962452d.
The supervisor stopped after 6.003 s on the **base**. Shard 3 wrote
ID 44 and its archive comparison raised on rejected. The other five
groups exited −15. Operator checked quiescence. No head, merge, reduction
or verification. No registration or width decision.

Preserved in codex/x316-width-census-ckpt at
ffb443b058e9b34aa53018e64df35f911d4092a5 under rows/X316/width-census.
Six headers and 11,11,8,18,18,13 captures by index, 79 in total. The
operator matched all 85 Git blobs to the worker and confirmed the remote
tip. Snapshot snap-dCOWvAG2, SHA256
2a0f5c00f3049b4ba413486a5daa7b53a87a349f654da55fd7f65a3be4a01d4f,
991232 bytes. Private inspection copies 19703915 bytes. No competing
snapshot. One private worker path appeared in a session diagnostic.
No such path was committed. Keep receipts private and suppress paths at
the source before sharing diagnostic output.

See [diagnosis](rejection-diagnosis.md). ID 44 had no capture loss,
and both estimates and standard errors match exactly. Its original and
present rejection flags differ. Never erase this discrepancy or refit
an already captured draw. Require a new reviewed verification rule before
continuation. No inference from the censored timing on full-scale success.

Ready/setup/helpers/restoration steps took 80.20, 54.83, 20.84, 18.79,
17.68 and 20.35 s. Backup 19.65, download and validation 64.59, push
18.62, blob check 33.63, cleanup 91.94 s. Initial free disk 34612520 KiB,
available RAM 32095748 KiB. Verify full receipt feasibility on resumption.
The operator verified the worker and disk absent. Creation to deletion
took 612 s, 0.17 hours or USD 0.0221 at the launcher rate. With smoke,
0.38 hours or USD 0.0494 before storage and transfers. No active jobs.
