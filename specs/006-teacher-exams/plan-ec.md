# Plan — spec 006, delivery EC: the class rehearsal

**Spec**: [spec.md](spec.md) § Deliveries, EC (US24; FR-133 … FR-135) · **Branch**:
`claude/ensayo-docente`, on top of spec 008 delivery PD (`claude/pasos-docente`, PR 330) ·
**Date**: 2026-12-23 · **Status**: list of fixes approved by the team's teacher (Clarifications,
session 2026-12-23, delivery EC).

## Summary

- **The rule, in the domain** (FR-133, FR-134): `src/domain/elo/console.py` replaces the rating
  threshold with three reasons — `stuck`, `inactive`, `low_accuracy` — in that order, with
  `STUCK_ANSWERS = 15` and `ATTENTION_MIN_ANSWERS = 10`. Each set's figures carry `attention` (the
  ids, as before) and `attention_reasons` (id as text → reason and step). An entry's `stuck` maps a
  course to the title of the step the student is stuck on; a course group reads its own course,
  «Todos» any.
- **Who is stuck** (FR-133): `api/routers/teacher.py` `_stuck_steps` reads, for each student and
  each course with a route that links them to the teacher, the route the student's map computes
  (`_course_route`, through PD's `_route_rows`), each course's items once; `_stuck_step` takes the
  current step when it is a practice step with `STUCK_ANSWERS` answers or more. The group's steps
  (PD, FR-132) carry `stuck` from the same function.
- **The time** (FR-135): both repositories' `get_teacher_dashboard_stats` add `last_answer_at`, the
  same `MAX(timestamp)` already read, as ISO UTC text (`src/infrastructure/persistence/times.py`).
  `last_activity` stays the day it was.
- **Screens**: the dashboard's flags from the set chosen, with the reason in words; the activity
  column shows «hace N min» / «hoy HH:MM» / the day; the dashboard and the group's steps ask again
  every minute (`refetchInterval`); the group's steps mark «⚠ Trabado».
- No schema change, no migration, no new route.

## Cost

The dashboard now reads each student's route for each routed course: three queries per student
and course, the same ones the student's own map runs. For a teacher with four groups of 35, about
420 small queries per load, once a minute while the dashboard is open.
