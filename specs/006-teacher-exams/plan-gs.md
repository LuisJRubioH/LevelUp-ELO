# Plan — spec 006, delivery GS: an attempt that ran out keeps what was answered

**Spec**: [spec.md](spec.md) § Deliveries, GS (US14; FR-089 … FR-091) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-02 · **Status**: for the owner's approval
(Clarifications, session 2026-12-02, delivery GS).

## Summary

- **No schema change.** The result JSON of the session carries `"ran_out": true`.
- **Repositories**: `list_ran_out_template_sessions(template_id=None, user_id=None)` — template
  sessions never submitted whose stored deadline is over; `complete_active_exam_session(...,
  allow_expired=False)` records one of them when asked. Its `submitted_at IS NULL` guard keeps the
  student's own submission and the sweep from both recording a session.
- **API**: `api/exam_submission.py` holds the grading that `/exam/submit` did inline
  (`grade_session`), now shared, and `finish_ran_out_sessions`, which grades a run-out session
  from its saved answers and records it. It runs every minute (`sweep_ran_out_sessions`, started in
  the lifespan, in a thread) and before the student's template list, pending list, history and
  open results, the start's refusal, the teacher's results (through `graded_attempts`), queue and
  export, and the observer's view. A photo pending the AI gets its proposal in a background thread.

## Out of scope

- Grading options that never reached the server; changing a submitted attempt.
