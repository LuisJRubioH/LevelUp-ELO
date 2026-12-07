# Plan — spec 008, delivery BR: drafts of questions for the olympiad's committee

**Spec**: [spec.md](spec.md) § User Story 9, FR-056 … FR-059. **Constitution check**: no layer,
schema or rating change; the domain module of IM gains one refusal; the generator lives in
`scripts/` because it uses sympy (R2: `domain/` takes no third-party library).

## Summary

The extraction left about 5,700 grade-8 statements in `items/source/` with their answer and
difficulty and no options (Implementacion/CABOS_SUELTOS.md D4). `scripts/draft_olympiad_items.py`
reads the two books, keeps the items whose answer is one and checkable, and proposes three wrong
options for each — every one the result of one error the draft names — in the import format of IM.

- **Which items** (FR-056): `numerico`, `ecuacion` with one solution, `simbolico`; left out, and
  counted by reason: an open doubt of the extraction (`verificar`), a figure or a context the draft
  lacks, boxes to fill, options already written, an open request (explain, justify, V o F), a price
  written with `$`, a decomposition asked as a number, the general equation of a line, an
  expression too long for an option.
- **The errors** (FR-057), applied once at one place of the tree sympy reads without evaluating:
  - numbers and equations: a term's sign changed, an exponent forgotten, the base multiplied by
    the exponent, a root forgotten, multiplying instead of dividing, numerators and denominators
    added, a term moved across without changing its sign; then the generic ones (off by one, the
    decimal comma moved, the fraction inverted, the result's sign);
  - expressions: a term's sign changed, a term left out, a coefficient halved or doubled, an
    exponent raised, a factor or the denominator left out, the exponent of a power of a sum
    forgotten, a letter left out of a single product.
  One error of each kind in turn, the place within an error varying by item; each candidate is
  kept only if it is not equivalent (sympy `cancel`) to the answer nor to another candidate, and
  of the answer's kind.
- **The statement** (FR-056): Hipertexto writes its formulas in LaTeX already; Caminos writes them
  with Unicode symbols (`16x⁴+2xy³`), turned into LaTeX token by token with a note to review.
- **Topic**: the book's unit gives a topic the course «Olimpiada 8.°» already has; the section is the
  subtopic. **Difficulty**: the book's, brought into 400–2000 with a note when it was outside.
- **Output** (FR-058): `items/drafts/olimpiada_8/<book>_u<NN>.json`, `{"aviso", "items"}`, each
  question with `"borrador": true`, `distractores` (option → error), `fuente`, `revisar`. The import
  ignores the extra keys and refuses `borrador` (FR-059), so a draft is stored only after a person
  removed the mark.

## Decisions

- **The drafts are committed**, as the deliverable the committee receives; the script is not run in
  CI against them (sympy's printing may change between the versions `requirements*.txt` allow), and
  a test checks instead that every committed question waits for review and is valid without its
  mark.
- **No random distractor**: an item with fewer than three distinct errors is not drafted.
- **Textbook statements are not unseen**: every file and question says so.

## Out of scope

Choosing the drafts, rewriting their data, the open answers of the extraction, other grades (the
books are of grade 8), any change to the admin's screen (the refusal shows as a row's error).
