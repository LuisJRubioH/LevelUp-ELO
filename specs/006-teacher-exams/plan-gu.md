# Plan — spec 006, delivery GU: each answer saved as it is marked

**Spec**: [spec.md](spec.md) § Deliveries, GU (US11; FR-078 … FR-081) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-02 · **Status**: for the owner's approval
(Clarifications, session 2026-12-02).

## Summary

- **Schema 13** (both engines, additive): `exam_saved_answers` (PK `session_id, item_id`;
  `selected_option`, `saved_at`) and `exam_saved_open_texts` (PK `session_id, question_id`;
  `answer_text`, `saved_at`). One row per item and per short question: a new mark replaces the
  last, a cleared one deletes it.
- **Repositories**: `save_exam_answer(session_id, item_id, option | None)`,
  `save_exam_open_text(session_id, question_id, text)`, `get_saved_exam_answers(session_id)`.
- **Routes**: `PUT /api/student/exam/saved-answer` and `PUT /api/student/exam/saved-open-answer`
  (204). `_session_taking_answers` gives the student's own session (404 otherwise), refuses a
  submitted one or one past its time and grace (409); the item must be the session's and the
  option the item's, the question one of the session's short ones (SO: drawn) — else 400. The
  resume (`_resume_exam`) adds `saved_answers` and `saved_open_answers`.
- **Screen** (`Exam.tsx`): a mark is sent at once and the short answer 700 ms after typing stops;
  a line says «✓ Respuestas guardadas», «Guardando…» or, when the server is not reached, that the
  answers stay on the device (the draft keeps them and the submission sends them all). A resume
  merges the server's answers with the device's draft for the same session, the draft winning.
- **Not changed**: the submission and its grading; the attempt rules (IN).

## Out of scope

- The final's live board (adjustment 14), which reads these rows.
- Grading a session whose time ran out unsubmitted from its saved answers (not decided; FR-026).
