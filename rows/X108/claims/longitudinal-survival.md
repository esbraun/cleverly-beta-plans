# Claim ledger: longitudinal-survival

Main-path words: 2,031 before, 1,974 after (budget 2,000). No cell moved; no code cell changed.

| cell | claim (short) | fate |
| --- | --- | --- |
| data-heading | the code renames the generator's columns | dropped (visible in the code; not a claim the reader needs) |
| data-heading | lines marked "simulation only" use the true answers | kept |
| protocol-heading | the description does not change the estimate; each result stores its ID (`protocol_fingerprint`) | reworded (dropped "records what the estimate means") |
| identify-heading | `study.identify` prints how the shares are computed and the conditions | reworded ("prints what each offer is adjusted for and what must be true"), absorbing the first sentence of `identify-reading` |
| identify-reading | the summary shows what each offer is adjusted for, and the conditions | moved into `identify-heading` (see above) |
| identify-reading | estimate computes shares one decision at a time (the "sequential g-formula") with outcome, offer and enrollment models | reworded (dropped the label "sequential g-formula"; the description stays) |
| identify-reading | well-defined treatment (also called consistency) | reworded (dropped the alias, which the output does not print) |
| identify-reading | four conditions; data cannot check the first three; overlap check partly checks the last | kept |
| estimate-heading | correction step (the "targeting" in TMLE) | reworded (dropped the library word "targeting") |
| assessment-reading | weakest group's weights are worth about 529 equally weighted patients, 78.8% | reworded ("effective sample size is about 529", defined in `assessment-heading`) |
| failure-heading | Kaplan-Meier treats death like leaving the plan, as if still at risk, so it estimates readmission in a world without death | reworded (two sentences joined) |
| failure-heading | the code fits `eliminate=["death"]` and compares with the true answer to the shortcut's question | reworded |
| failure-reading | each result records its question through its description's ID | dropped (repeats `protocol-heading` "each result stores its ID") |
| failure-reading | death-as-censoring flips the sign; competing-event answer is about the real world; death-as-censoring needs extra assumptions | kept |
