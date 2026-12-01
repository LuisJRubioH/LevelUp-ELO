# Plan — spec 006, delivery SO: a different test per attempt

**Spec**: [spec.md](spec.md) § Deliveries, SO (US10; FR-074 … FR-077) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-01 · **Status**: for the owner's approval
(Clarifications, session 2026-12-01, delivery SO).

## Summary

- **The rule** (`src/domain/exams/draw.py`, pure): `bands` sorts the bank by difficulty (then id)
  and cuts it into N bands whose sizes differ by at most one; `draw_items` takes one item per band,
  an unseen one when the band has it; `draw_open_questions` takes one open question of each kind,
  the unseen first; `valid_draw` allows 0 or 1 … the bank's size. The random source is the
  caller's (`random.SystemRandom` in the route, a seeded `Random` in the tests).
- **Schema 12, completed** (not yet deployed, so redefined in place as AB's 11 was):
  `active_exam_sessions.open_question_ids` — the open questions a session drew, JSON; NULL = every
  open question of the template, as before. `exam_template_rules.draw_count` came with IN.
- **Repositories**: `create_active_exam_session(..., open_question_ids=None)`; the session reads
  return it; `list_template_seen(user_id, template_id)` — the items and open questions of the
  student's sessions and submissions of the template.
- **Student routes**: the start draws when `draw_count` > 0 (after the template's items are
  checked, before the order of AL); a resume, the submission and the photo upload use the session's
  open questions (`_session_open_questions`); the template list says the attempt's number of items.
- **Teacher routes**: `draw_count` on create, edit (locked once started, FR-073) and duplicate;
  larger than the template's items is 422.
- **Screens**: the form's «Preguntas de opción múltiple por intento» (0 = all) with the advice to
  select three times as many; the card says «Sortea N de M preguntas».

## Out of scope

- A draw that also balances topics or thinking (pensamiento) inside each band.
- The question bank itself (adjustment 8).
