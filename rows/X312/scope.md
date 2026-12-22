# X312 Name text time, event and score columns

Audit follow-up row · S4 · found by the implementation review of batch D (X303) · fix

## Evidence

At cleverly-tmle `4b1b2f40b`, a text column in these roles raises a plain `ValueError` that names a
value and no column. Each was read from the code, or run, by the review
(`impl-review.md` in X196's folder at plans commit `6ff688fa8`; `archive/INDEX.md` lists it).

- The time and event casts in `survival/engine.py` (`ContinuousSurvivalTMLE._container`) and
  `survival/data.py` (`ContinuousSurvivalData.from_frame`).
- The same casts in `survival/_longitudinal_data.py:287-289`. Lines 291-306 there also do not name a
  missing covariate column.
- The score column in `study.py` (`IdentifiedEffect._external_score`).

X303 kept these on purpose: its scope keeps the other error types as they are.

## First step

Read `column_array` in `utils/frames.py`, which names a text column, and what each cast accepts today.

## Acceptance criteria

- Each route raises a `DataError` that names the column and its role before any fit.
- A column that holds numbers in an object, nullable, sparse or arrow dtype keeps its values.
- Numeric-looking text is refused, as in every other numeric role.
