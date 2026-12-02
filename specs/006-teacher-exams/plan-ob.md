# Plan — spec 006, delivery OB: read-only accounts for an institution's teachers

**Spec**: [spec.md](spec.md) § Deliveries, OB (US13; FR-085 … FR-088) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-02 · **Status**: for the owner's approval
(Clarifications, session 2026-12-02, delivery OB).

## Summary

- **Schema 14**: `users.observer_institution TEXT` (NULL: an ordinary teacher), additive on both
  engines (`_add_observer_accounts`). Not a new role: `users.role` has a CHECK that only a table
  rebuild could change (R8).
- **Repositories**: `create_teacher_account(..., observer_institution=None)` marks the account and
  records `observer_created` with the institution; `get_user_by_id` and `get_accounts_admin` return
  the mark; `create_group_for_teacher` refuses a marked account. New reads:
  `list_group_students_activity(group_ids, days)` (display name, grade, group, answers in the
  window, last activity; active, non-test students by main group) and
  `list_templates_for_groups(group_ids)` (non-archived assignments with title and course).
- **API**: the current user carries `observer_institution`; the sign-in and `/me` return it.
  `refuse_observer` joins the teacher router's dependencies (403 on every teacher route);
  `require_observer` guards the new `GET /api/observer/summary`. `POST /api/admin/observers`
  creates the account (temporary password, as a teacher's). `api/exam_attempts.py::graded_attempts`
  is the teacher's results computation moved out of `teacher.py`, so the observer's grades are the
  teacher's grades.
- **The summary**: the groups whose institution matches by `comparable_key`, their students, every
  assigned test with each student's submitted attempts and counted grade (`practice` marked), and
  the manual grade changes of those students — without `changed_by` and without the answer's code.
- **Screens**: `pages/Observer/Observer.tsx` — three tabs (participation, test results, manual
  changes), no export, no control that writes; `homeFor` sends an observer there after signing in
  or changing the password, and the teacher routes redirect it. The admin's users page gains «Crear
  observador (solo lectura)» and marks observers; the group pickers leave them out.

## Out of scope

- An observer of several institutions; an observer's export; a student's detail beyond the
  summary's figures.
