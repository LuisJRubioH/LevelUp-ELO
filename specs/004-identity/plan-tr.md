# Plan — spec 004, delivery TR: a teacher resets a student's password

**Spec**: [spec.md](spec.md) § Deliveries, TR (US11; FR-097) · **Branch**: `claude/grupos-y-claves` ·
**Date**: 2026-12-23 · **Status**: approved by the team's teacher (Clarifications, session
2026-12-23).

- **Route**: `POST /api/teacher/student/{student_id}/reset-password` in `api/routers/teacher.py`:
  `_require_teacher_student` (404 for anyone not in the teacher's set), a temporary password from
  `generate_temporary_password`, then `close_user_sync` as the admin's reset does.
- **Repositories** (both engines): `teacher_reset_student_password(teacher_id, student_id,
  temporary)` checks again, inside the transaction, that the teacher is active and approved and the
  student is active, not a test account and in the teacher's set; sets the hash,
  `must_change_password` and the next security version; writes `audit_account_events` with the
  teacher as actor and action `password_reset`. Never the password.
- **Screen**: a «Contraseña» section in the student's panel with «Restablecer» after a
  confirmation; the temporary password shown once.
- No schema change.
