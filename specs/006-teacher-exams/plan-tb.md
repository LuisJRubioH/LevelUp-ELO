# Plan — spec 006, delivery TB: the final's board

**Spec**: [spec.md](spec.md) § Deliveries, TB (US19; FR-107 … FR-111) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-03 · **Status**: for the owner's approval
(Clarifications, session 2026-12-03, delivery TB).

## Summary

- **No schema change.** Repositories: `list_template_live_sessions(template_id)` — every kept
  session of a template (student, items, submitted, time over) with the options saved in it (GU).
- **Domain**: `src/domain/exams/board.py` — `board_code` / `unique_codes` (three letters and a digit
  from a hash of test and student), `right_so_far`, `podium` (criteria 1 and 2 through
  `classify_block` with the tie-breaks rule and no previous phase; equals marked `tied`),
  `main_prize` (option A, percentage; option B, z-score within the test's finalists).
- **API**: `api/final_board.py` — `live_board` (students of the assigned groups by institution,
  running sessions' saved options checked against the items' keys on the server, submitted
  attempts from `graded_attempts`, each test's weights) and `awards_board` (from
  `template_classification`; nothing named while a grade is pending).
  `GET /api/teacher/board/live?templates=…`, `GET /api/teacher/board/awards?templates=…&criterion=…`.
- **Screen**: «Tablero de la final» on the exams page picks the tests and opens
  `/teacher/board?templates=…` — a full-screen page with «En vivo» (refreshed every 5 s) and
  «Premiación» (the criterion, then the podium and the main prize, or how many grades are pending).

## Out of scope

- The final's written tie-break problem (criterion 3); a countdown per finalist; a spectator view
  of the League's exhibition.
