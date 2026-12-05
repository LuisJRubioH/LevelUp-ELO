# Plan — spec 006, delivery PA: the final's sheets on paper

**Spec**: [spec.md](spec.md) § Deliveries, PA (US21; FR-117 … FR-122) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-05 · **Status**: for the owner's approval
(Clarifications, session 2026-12-05, delivery PA).

## Summary

- **Storage.** Schema 20, both engines, additive (`_add_paper_sheets`):
  `active_exam_sessions.paper_by`, `paper_at` (a sheet is the attempt's session, marked);
  `exam_sessions.paper` (0/1: the submission came from a sheet); `exam_paper_captures (id,
  session_id, template_id, user_id, captured_by, kind 'capture'|'correction', reason, before_json,
  after_json, created_at)`, indexed on `(template_id, session_id)`.
- **A sheet is an attempt.** Preparing one draws it as `exam_start` does — the draw is extracted to
  `draw_template_attempt` in `api/routers/student.py` — or marks the running session
  (`mark_paper_sheet`), and moves its `expires_at` a year ahead so it never runs out while it
  waits. `count_template_attempts` and `list_ran_out_template_sessions` skip a waiting sheet
  (`paper_by IS NULL`), so the GS sweep never grades it. Its capture goes through
  `complete_active_exam_session(..., allow_expired=True, paper_capture=…)`: the same grading and
  recording as a submission, plus `exam_sessions.paper = 1` and the 'capture' log row, in one
  transaction. `correct_paper_capture` regrades the options and short answers and logs a
  'correction' with its reason, before and after; a procedure's grade stays the queue's.
- **The student's side.** `_attempt_state` reports `paper` for a waiting sheet; start, saved
  answers, submit and the procedure photo answer 409 «Esta prueba la presentas en papel…».
- **The reads.** `graded_attempts` carries `paper` per attempt and `paper_waiting`; the
  classification marks `paper`, `paper_waiting` (pending: the block stays provisional; the domain's
  `closed` now reads `pending`) and `paper_corrections`; the record notes them; the board shows
  `paper` for a waiting sheet and leaves it out of the live sessions.
- **Routes** (`api/routers/paper_sheets.py`, author or co-organiser, never an observer):
  `GET /api/teacher/exam-templates/{id}/paper`, `POST …/paper/sheets`, `GET …/paper/print`,
  `GET /api/teacher/paper-sheets/{sid}`, `POST …/photo`, `POST …/capture`, `POST …/correction`.
- **Screen.** «Exámenes»: «Hojas en papel» on a non-practice card opens `PaperDrawer.tsx` — the
  finalists with their state, «Preparar e imprimir», «Digitar» (letters, short answers, each
  procedure's photo or «en blanco», a review before saving) and «Corregir» (with its reason).
  `PaperPrint.tsx` at `/teacher/paper-print` prints the sheets (print CSS: a page per sheet and
  per procedure). The classification and the board mark paper.

## Out of scope

- Reading a sheet's marks automatically, double entry, sheets for a practice test, a server-side
  PDF.
