# X338: answers to the independent reading of the study

The [reading](study-reading.md) of cleverly-tmle e7f08e4c confirmed the laws, truths, quotas and all 58 gates, and refused the pilot: 2 blockers, 4 majors, 4 minors. Commit 05dc4009 repairs them. No gate, law, size or seed changed.

| Finding | Answer |
| --- | --- |
| Blocker 1, invalid rows can pass | Before anything is counted, each row must hold every value, the size, the gated coefficient, its truth, a coverage that its own interval gives, and a number from its data seed. The codes must name every coefficient and agree with the gated row. Rows under another stream or number are refused |
| Blocker 2, lost evidence | A row names the interval it reads and keeps the other one, both labels and the mean omission. A `detail` record keeps every coefficient, plan mean, contrast and history of both fits. It stays in the pilot's blocks and in the checkpoints of the run, because it would make the committed rows too large. The readings add the centres and the error over the spread, which gives I8 its own centre |
| Major 1, identity and completeness | A pilot block has a record with its IDs, failures, code and row digest. The pilot demands each ID once, as a pair or a failure. A declared stream passes only when it is whole. A smoke is always red, and a smoke of 0 draws is refused. The merge of the run already refuses a missing key or another commit |
| Major 2, E2 IDs 2000 to 5999 | Those draws are of phase 0. The design review misnamed them, and is corrected. The pilot draws in phase 1 |
| Major 3, recovery | The record is written last, so an interrupted block is fitted again. `--collect` fits nothing, builds every table before it writes one, and returns 1 on a stop. A block of 50 draws takes about a minute, so single draws have no checkpoint |
| Major 4, limits | A shard enforces its limits on time, CPU time, memory and failures. Plan and brief now agree on 8 shards |
| Minor 1, citation | The study page will cite the check against the old library |
| Minor 2, 32-bit seeds | Kept. The learners take no longer seed. Equal split seeds on different data make no draws equal |
| Minor 3, a stream without a fit | It has probability 0, and its block is read |
| Minor 4, a loss on the line | Counts are compared as integers |
