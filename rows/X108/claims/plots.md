# Claim ledger: plots

Main-path words: 2,414 before, 1,855 after (budget 2,000).

Structural change: the page had no "Go deeper" heading. The `interpret` markdown cell moved up to sit
directly after `tilt-reading`, and `node-overlap-heading` now opens with `## Go deeper` and a
one-sentence lead. So the sections "Did patients keep a chance of the offer at each visit?"
(`node-overlap-heading`, code `node-overlap`, `node-overlap-reading`), "What is each group's risk
when event times are exact?" (`exact-heading`, code `exact-curve`, `exact-curve-reading`, code
`exact-overlap`, `exact-overlap-reading`) and "Do a method's intervals cover the true value?"
(`zipper-heading`, code `zipper`, `zipper-reading`) now come after "Go deeper", with their headings
demoted to level three. No code cell moved: the code-cell order is unchanged, and only the
`interpret` markdown cell changed position. The margin is larger than 25 words because the three
moved sections are the page's only figures that need other data, and they form one block; no prose
was cut.

| cell | claim (short) | fate |
| --- | --- | --- |
| interpret | page shows one simulated draw; readings describe these data only | kept |
| interpret | the three confounding figures show how strong a confounder would have to be, or how far an invented one moves the estimate, none shows whether one exists | kept |
| interpret | on real data there is no true value, so `truth=` drops out | kept |
| interpret | the coverage figure needs a simulation you design | reworded ("the last figure" now names the coverage figure under "Go deeper") |
| node-overlap-heading | (new lead) the last three figures need other kinds of data: offers at several visits, exact event times, a method run on many samples | new sentence, no claim removed |
| node-overlap-reading | all claims (panels, chances near 0, weights 8.63 to 10.89, effective n) | moved after Go deeper (section "Did patients keep a chance of the offer at each visit?"), unchanged |
| exact-curve-reading, exact-overlap-reading | all claims (risks, band, -0.202, experimental one-year estimates, floor 0.023, 0.668) | moved after Go deeper (section "What is each group's risk when event times are exact?"), unchanged |
| zipper-reading | all claims (44% of 100 cover 1.750, misses below, bias from wrong models) | moved after Go deeper (section "Do a method's intervals cover the true value?"), unchanged |
