# Accuracy round 2 (fresh Opus medium): APPROVE WITH CHANGES

Tests: links and prose 3292 passed; runtime (not slow) 85 passed. No anchor broken (no inbound link to the renamed headings; #the-shared-study-design kept). All nine notebook markdown edits true to their pages.

Findings (applied in draft 3):
1. Point-treatment row: "its interval may then be too narrow" has the wrong direction in a documented case (dr-tmle/theorem.md:536: conservative). Row now says the page shows what happens when one or both models are wrong.
2. "Every page rests on four conditions" reads as complete; survey needs missing at random, time-to-event and offers need no unrecorded cause of dropout; "either option" misfits three-level pages. Now "at least four ... pages with missing outcomes or dropout name one more"; "each option".
3. Collaborative 93% is for an in-sample fit while the first example cross-fits: dropped "(the method of the first example)"; point-treatment method row now says it cross-fits.
4. Time-to-event time zero at discharge restored.
5. Correction-step gloss acceptable.
Out of scope noted: navigation.py:203 docstring says the second decision is at "day seven"; the longitudinal page says day 31 (carried to (L)).
