# Plan — spec 006, delivery CO: the code on the sheet and the same photo twice

**Spec**: [spec.md](spec.md) § Deliveries, CO (US12; FR-082 … FR-084) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-02 · **Status**: for the owner's approval
(Clarifications, session 2026-12-02, delivery CO).

## Summary

- **No schema change.** The code is the answer's (`answer_code`, AB2); `file_hash` is stored since
  AB1.
- **Repositories**: `ensure_open_answer_codes(session_id, template_id, user_id, question_ids)`
  inserts the session's procedure answers that are missing (`ON CONFLICT DO NOTHING`; no text, not
  submitted) and returns question id → answer id. The open-answer rows now carry `file_hash`. The
  reads that matter already skip unsubmitted rows: the queue, the results, the student's open
  results, the AI's proposal; the photo upload and the submission upsert the same row, so its id
  and code never change.
- **Domain**: `same_photo(answers)` (`open_answers.py`) — answer id → the ids sharing its
  fingerprint.
- **Routes**: the start and the resume pass the session and the student to `_open_statements`,
  which reserves the codes and returns `code` with each procedure question. The queue adds
  `same_photo_as` (codes) and the «Abiertas» sheet `misma_foto_que`.
- **Screens**: the procedure question shows the code in large type, with «escribe en tu hoja este
  código, y nada más»; the queue warns «Misma foto que R-…» and reminds that the sheet must carry
  the answer's code.
- **Amended pin**: AB1's `test_a_typed_answer_to_a_procedure_is_refused` now checks that nothing
  was submitted and no text kept, since the procedure's row exists from the start.

## Out of scope

- Reading the written code from the photo, likeness between photos, comparison across templates.
