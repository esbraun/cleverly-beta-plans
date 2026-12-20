# G primary placebo readout release

The [independent preflight](../reviews/G-band-primary-reader.md) conditions are met for the two primary summaries only. The [three released windows](G-band-release.md) and no others appear under the private fit prefixes and in the canonical tree. Fit freeze `83b6258843cb6f82e8f94d73522afc02c7c37b90`, pinned library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Use **READ_REV = `e6bb2051c5fa5d8e9dda270b4a26ed9ab16b0324`** containing canonical tree `26d5f0fcb200e72c24c9a83014338798474be6b1`. Primary only. All nine modules, worker, design, pilot wave and brief unchanged. Later shared dispatcher arms leave G inputs and cleanup unchanged.

| Window | Verified receipts | Trial digest | Tree peak KiB | Staging MiB |
| --- | ---: | --- | ---: | ---: |
| PJ1 0–1249 | 18 | 71457c8b3b071e618d28072e01ee09c1e1b4bfd3fb316dd619c8f3d0fb3f1d4c | 2665292 | 4.1 |
| LJ1 0–624 | 38 | b79c62c43a875899baef29f3e56c6d7a300fc96d41388096834c562fb6c710ae | 3698680 | 2.5 |
| LJ1 625–1249 | 33 | cbd1182350a20e10e34655547ec278ed8fc1f603f3c1bea669669352e8319f0e | 2800696 | 2.3 |

Coordinator rechecked each ordered file digest against its verification log. All 2,500 compressed records in place. Three matching waves, six clean statuses, 86 log and stderr pairs with all stderr empty including live copies. No extra files, pending attempts, failed trials, unfinished uploads, active workers or retained worker disks. No restart or duplicate assignment.

Execute the [two primary reader commands](G-band-main.md#primary-readout) with both endpoints, PJ1 on study-efa-g-band-read-primary-p0-s1-of-1 and LJ1 on study-efa-g-band-read-primary-l0-s1-of-1, same names for private prefixes. Separate one-hour 8-vCPU 32-GiB workers, two reserved hours at USD 0.13 per hour planning rate before storage and transfers. Recheck fleet, budget, prefix and pin immediately before dispatch. Coordinator launches using the budget launcher and pushes verified records to external/follow-up-audit-2026-12-19. In-session runner maintains foreground polling every few minutes and through cleanup. Follow every record, status, error and custody check in the brief and preflight. No fitting, recovery or confirmation. Stop for review of both readouts.
