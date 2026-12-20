# Band-rank placebo · first production allocation

The [independent review](../reviews/G-band-main-review.md) and [pilot](../G-band-pilot-results.md) clear the three fresh primary packets in the [production brief](G-band-main.md). Authorize **only primary fitting and its required verification** at plans `83b6258843cb6f82e8f94d73522afc02c7c37b90` and library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Coordinator launches, verifies and pushes. Sol supervises in session. Keep all commands, seeds, gates and verification passes frozen. No decision from partial records.

| Job | Worker and private artifact prefix relative to configured root | Half-open range | Endpoints |
| --- | --- | --- | --- |
| `rmain-gband-primary-p0` | `study-efa-rmain-gband-primary-p0-s1-of-1/` | PJ1 0 1250 | both |
| `rmain-gband-primary-l0` | `study-efa-rmain-gband-primary-l0-s1-of-1/` | LJ1 0 625 | both |
| `rmain-gband-primary-l1` | `study-efa-rmain-gband-primary-l1-s1-of-1/` | LJ1 625 1250 | both |

Use the existing budget launcher on a clean private 8-vCPU, 32-GiB Linux worker per command. Two-hour lease each, six VM hours total before early retirement. At the guide rate USD 0.13 per VM hour this reserves USD 0.78 before transfers and storage. Recheck prefix, spend, live fleet, reserved hours and storage immediately before dispatch. One command per worker with seven process lanes and single native threads, 3 GiB free margin and 55-minute whole command ceiling including setup (`timeout -k 40 3260`). Preserve after each upload to `external/follow-up-audit-2026-12-19`. Poll in foreground every few minutes through completion, reconcile all packet hashes, status, terminal receipts, survivors, staging space and memory, verify the branch deposits and retire VM and disk. No concurrent dispatch on a timing worker. No repeat or restart of any started index. Interruption or missing verification triggers the hold in the brief and its review addendum.

Readout awaits complete primary deposits and a separate release with a new pin. Neither confirmation nor missing-only recovery has been released.
