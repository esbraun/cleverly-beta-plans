

## r1-im (1 cells finished, 2026-12-06T23:58:25Z)
| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| build-R1 | completed | 100000 | 100 | L1 | - | - | - | 1.46 | - | 1200 | 1200 |

## r1-hz (1 cells finished, 2026-12-07T01:53:41Z)
| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| build-R1 | completed | 100000 | 100 | L1 | 1794.7 | 1656.7 | 136.0 | 1.88 | 17.63 | 400 | 400 |

## default-im (1 cells finished, 2026-12-07T06:54:14Z)
| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| build-default | timed_out | 100000 | 100 | default | - | - | - | 1.24 | - | None | None |

## threads-im (2 cells finished, 2026-12-07T10:04:48Z)
| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| build-R1-jobs4 | completed | 100000 | 100 | L1 | - | - | - | 2.72 | - | 1200 | 1200 |
| build-R1-tl4 | completed | 100000 | 100 | L1 | - | - | - | 1.44 | - | 1200 | 1200 |

## r2-im (1 cells finished, 2026-12-07T12:57:11Z)
| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| build-R2 | completed | 100000 | 300 | L1 | - | - | - | 2.37 | - | 1200 | 1200 |

## r2-hz (1 cells finished, 2026-12-07T14:16:07Z)
| cell | status | n | p | learner | wall s | learner s | overhead s | peak GB | peak above data, designs | fits counted | planned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| build-R2 | completed | 100000 | 300 | L1 | - | - | - | 2.87 | - | 400 | 400 |

## Wall times from worker.json (the table prints "-" when a cell has no warm repeat)

Cold-fit wall seconds, learner seconds. Harness cells are at n = 100000, 20 intervals, binary treatment.

| ladder | cell | p | cold wall s | learner s | note |
| --- | --- | --- | --- | --- | --- |
| r1-im (iterated mean) | build-R1 | 100 | 3669 | 3533 | 1200 fit calls |
| r1-hz (hazard) | build-R1 | 100 | 1773 | 1635 | 400 fit calls; 3 warm repeats 1772, 1803, 1795 |
| default-im | build-default | 100 | timed out at the 5 h cap | | default learner, no fit finished |
| threads-im | build-R1-tl4 | 100 | 3600 | 3468 | |
| threads-im | build-R1-jobs4 | 100 | 3922 | 12911 | learner seconds sum across 4 jobs; relaunched after a worker restart |
| r2-im | build-R2 | 300 | 10447 | 9536 | |
| r2-hz | build-R2 | 300 | 4817 | 4531 | |

Notes: the worker was restarted twice during the threads ladder; the interrupted jobs4 cell was rerun from scratch by the resumable command. No cell was flagged killed or memory_budget. Peak RSS stayed under 3 GB. Not checked: the LOADED flag, since the worker.json had no flags key; the machine ran only this job.
