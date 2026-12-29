# X334 plan rev 16: check of the independent challenge

In progress, 2026-12-29. The report is not in yet. Its first six leads were checked against the build at `d68f6ab2` by reading the code, and by an exact binomial count for the last one. The plan is revised once, after the report.

| lead | verdict | what the next revision takes |
| --- | --- | --- |
| The median over repeated splits fails when the flag differs between splits | **confirmed**. `median_estimates` (`influence.py:6026`) raises when the draws carry different support records, and `with_precedent_status` aligns only inference statuses. The rate of failures is not checked | The flag of a median is decided once, over all splits, before the draws are combined. To settle: whether a flagged median also gets the added part. Test: draws of which one is flagged |
| Held designs count later visits as nodes | **confirmed**. `_regimen_record` (`longitudinal/estimator.py:6189`) appends a node for each identity visit of a held design. `len(population.nodes) > 1` would then flag contrasts with one treatment decision | Count the treatment decisions, without the identity nodes (`is_held_node`). Test: a held design keeps the rule for one node |
| The first study row and a control ask opposite things of one interval | **confirmed as a gap in the text**. At `half_hidden` and `two_stochastic` the interval with nothing added is the control that must fail | The first row of those two cells has no coverage gate |
| The unflagged row of the primary study passes with a chance under .99 | **confirmed**: .990 at a coverage of .959 on 880 fits, and .96 at .955. The primary has the law and size of the calibration cells, which read 5,700 such fits | At the primary scenarios the unflagged row is reported and not gated |
| With one node, 32% of `supported` fits of a tilt have an SE over 1.3 times larger | open, no script. By design: with one node the part is added without a label (Eric's choice), and the searches cover that | none so far |
| Laws where unflagged fits cover under .88, one with 400 rows at .838 | open, no script. The kind is known (few unflagged fits, chosen by their outcomes). The value is lower than in the plan's searches, whose smallest size is 1,000 rows | if confirmed, the docs may not give .88 as the lowest value |
