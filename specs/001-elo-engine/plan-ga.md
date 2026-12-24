# Plan — spec 001, delivery GA: a teacher's group from another of their groups

**Spec**: [spec.md](spec.md) § Deliveries, GA (US12; FR-028x) · **Branch**: `claude/grupos-y-claves` ·
**Date**: 2026-12-23 · **Status**: approved by the team's teacher (Clarifications, session
2026-12-23).

- **Route**: `POST /api/teacher/groups/{group_id}/members/from/{source_group_id}` in
  `api/routers/teacher.py`. Both groups must be the teacher's (`get_groups_by_teacher`) and the
  target must have a course; else 404. The source's students are the teacher's links through it
  (`get_teacher_student_links`, spec 006's set). A semillero student without a grade is skipped,
  as `enroll_by_invitation` refuses them.
- **Repositories** (both engines): `enroll_in_teacher_group(teacher_id, user_id, group_id)` checks
  the group is an active, approved teacher's with a course, answers `already_member` when the
  enrolment with that group exists, and otherwise enrols through `_enrol` — the writes of a
  redeemed invitation — in one transaction.
- **Screen**: a section in the group's panel, under the invitations: pick another of the teacher's
  groups, «Agregar», and the counts.
- No schema change.
