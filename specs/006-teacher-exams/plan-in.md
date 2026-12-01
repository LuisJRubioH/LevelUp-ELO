# Plan — spec 006, delivery IN: attempts and practice tests

**Spec**: [spec.md](spec.md) § Deliveries, IN (US9; FR-068 … FR-073) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-01 · **Status**: for the owner's approval
(Clarifications, session 2026-12-01, delivery IN).

## Summary

- **Schema 12** (both engines, additive): `exam_template_rules` (`template_id` PK, `max_attempts`
  default 1 with 0 = unlimited, `practice`, `open_weight` 0–100, `draw_count` 0 = all — read by
  delivery SO), and `exam_sessions.active_session_id`, the session a submission came from: an
  attempt's responses are keyed by the submission, its open answers by the session (AB). A template
  with no rules row keeps the defaults, so no data changes.
- **Domain** (`src/domain/exams/attempts.py`, pure): `rules_or_default`, `attempts_left`,
  `may_start`, `attempt_grade` (multiple choice × (1 − w) + the open questions' mean × w; an
  undecided procedure counts 0 and marks the grade pending) and `counted_attempt` (the first with
  one attempt; else the best, the earliest on a tie). `template_results` takes the session that
  counts per student.
- **Repositories**: `set_template_rules`, `get_template_rules`, `count_template_attempts`
  (submissions plus sessions run out unsubmitted); `get_open_template_session` returns the latest
  unsubmitted session; the student listings keep a template while its submissions are fewer than
  its attempts; the open-answer rows carry their session.
- **Student routes**: `_attempt_state` (rules, the running session, the attempts used — a session
  run out within the submission grace counts though the repository does not see it yet — and those
  left) drives the start (resume, else start while attempts are left, else 409 with the reason) and
  the listings, which now say `max_attempts`, `attempts_left` and `practice`. A submission is
  refused only when the template's other attempts already used them all.
- **Teacher routes**: create, edit and duplicate carry the rules; an edit of them on a started
  template is 409 (FR-073). The results compute every attempt's grade, keep the one that counts per
  student, and add `grade`, `grade_pending`, `attempts` and the template's rules.
- **Screens**: the template form gains «Intentos y calificación» (attempts, practice mark, open
  weight); the cards and the results say them; the student's lists say the attempts left and mark a
  practice test.

## Out of scope

- Drawing each attempt's questions (delivery SO, which reads `draw_count`).
- The classification, tie-breaks and records that ignore practice tests (adjustments 9 to 11).
