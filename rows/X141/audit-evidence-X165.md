# X141 audit evidence from X165

`StructuralNestedMean` and `BlipProjection` take no `max_memory_bytes` and run no memory guard
before their learners (cleverly-tmle `7f92b9e2`). BlipProjection at 300k x 100 with L0 passed 9.6
GB and was stopped by the X145 harness guard, not by the library (`external-review/library-audit-2026-12-06/evidence/X165/scale/blip-L0-table.md`).
The learned-regimen route goes through LTMLE's guard. The memory itself is X165-F11 (owner X137);
the missing guard is a guard-coverage item for X141.
