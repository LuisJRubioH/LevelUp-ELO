# Plan — spec 009, delivery GB: groups in a batch

**Spec**: [spec.md](spec.md) § Deliveries, GB (US5; FR-025 … FR-027) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-02 · **Status**: for the owner's approval
(Clarifications, session 2026-12-02).

## Summary

- **No schema change.** A group already carries `institution`, `grade` and `course_id`.
- **Domain** (`src/domain/student_import.py`, pure): `group_batch_plan(institutions, grades,
  olympiad, existing)` — the institutions as stored, one per `comparable_key` (FR-024), the grades
  6 … 11; one row per pair with `group_batch_name` («<institution> · <grade>.°»), the course
  `olimpiada_<g>` (spec 008 `olympiad_course`) when asked, and `action` `create` or `exists`
  against every group's institution key and grade; problems for no institution, no grade, a grade
  outside 6 … 11, more than 40 institutions or one over 200 characters.
- **Route**: `POST /api/admin/teachers/{teacher_id}/groups/batch` (admin only, the router's role
  check) — `dry_run` (default) returns the plan; otherwise each `create` row goes through
  `create_group_for_teacher` (the one-by-one path and its checks: active admin, approved teacher,
  existing course, unique name per teacher) and each row reports `created`, `exists` or `error`
  with the refusal's message. Repositories unchanged.
- **Screen** (`Admin/Groups.tsx`): «Crear grupos en bloque» — teacher (approved, active), the
  institutions one per line, the grades (all checked), «Con la materia Olimpiada de cada grado»,
  «Revisar» (the plan, what exists marked) and «Crear N grupos».

## Out of scope

- One teacher per institution or grade in a batch; editing or deleting in a batch; reading the
  institutions from the form.
