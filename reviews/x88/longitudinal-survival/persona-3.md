# Persona review, round 3: longitudinal-survival.ipynb

Reviewed cleverly-tmle branch claude/project-thread-rhauxq @ 33fed3f. Fresh isolated reviewer that
read only the persona packet and the page. Summary of its report.

## Blocking (1)

- protocol code comment: it names only five of the ten `StudyProtocol` keyword fields, and the code
  adapts a shared example the reader will not have. Fixed: the comment lists all ten keywords and
  which take a tuple of sentences.

## Tells

- "no clear change, though ... up to 5.8 is not ruled out" in three places. Fixed: contrasts-reading
  states only that the interval includes zero; At a glance and the conclusion keep it.
- Digit-by-digit ranges in the two collapsed Details blocks. Accepted: they are the evidence for the
  100- and 400-refit claims, read only on demand, and the callback checks each against the probe log.
- Narration "The first cell loads the libraries". Fixed (removed).
- One dense sentence in refute-checks-reading (Go deeper). Accepted.

## Minor

pseudo_learner constraint; what models days 1 to 30; "explicit-adjustment"; warning terms (Kish,
Edgeworth, BCa) with an action given; `time` index on the weights table; "refuses" not saying an
error is raised; "doubly robust" in Details; long footer. None blocks the reader; left as they are
or covered by the existing readings.

## Quiz

Q1 to Q7 correct against the key, with supporting cells. Q4 gave the shorter consistency wording.

## Structure

Order "clear and predictable". At a glance gives the answer before any code and is "good enough to
paraphrase to a manager immediately". Notes: "Describe the study and its assumptions" also holds the
column declaration; "The data" opens with the import cell; "Try to break the result" starts with a
refit.
