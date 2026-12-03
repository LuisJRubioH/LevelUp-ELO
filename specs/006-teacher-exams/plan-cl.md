# Plan — spec 006, delivery CL: the classification and the next phase

**Spec**: [spec.md](spec.md) § Deliveries, CL (US15, US16; FR-092 … FR-098) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-02 · **Status**: for the owner's approval
(Clarifications, session 2026-12-02, delivery CL).

## Summary

- **Schema 15**: `exam_template_rules.quota` (0), `tie_rule` (`all`), `previous_template_id`
  (NULL), additive on both engines (`_add_exam_classification`); `set_template_rules` and
  `get_template_rules` carry them.
- **Domain**: `src/domain/exams/classification.py` — `classify_block`, `classify` (competition
  ranks; `all` by grade; `break` by grade, open score, top-level score, previous phase; an
  unresolved tie at the cut; provisional while a grade is pending), `top_level_score`, `admitted`.
  `attempts.open_part` is the open part of `attempt_grade`, now shared.
- **API**: `api/classification.py::template_classification` reads the template's assigned groups,
  their students (`list_group_students_activity`), the attempts (`graded_attempts`), the items' top
  third by difficulty (`draw.bands`) and the previous phase's counted grades; `admitted_to` answers
  whether a student may take a later phase. `GET /api/teacher/exam-templates/{id}/classification`;
  the observer's tests carry their institution's blocks. The student's template list, pending list
  and start apply `admitted_to` (403 with the reason). The template form's rules accept and return
  the three fields; they are outside the started-template lock.
- **Screens**: the template form's «Clasificación» fieldset (quota, tie rule, previous phase); a
  «Clasificación» button opening `ClassificationDrawer` — one table per institution and grade, with
  the grade, the tie-breaks' scores, the rank and the status, and whether the block is closed; the
  observer's results table gains a «Clasificación» column.

## Out of scope

- The records (adjustment 11), the final's written tie-break problem and its main prize.
