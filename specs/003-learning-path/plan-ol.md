# Plan — spec 003, delivery OL: the olympiad courses share the Colegio route

**Spec**: [spec.md](spec.md) § Deliveries, OL (US9; FR-066) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-01 · **Status**: for the owner's approval
(Clarifications, session 2026-12-01). The courses are spec 008 delivery O.

## Summary

- **One rule (domain).** `lesson_course(course_id)` in `src/domain/learning/prealgebra.py`: the
  course whose progress a course's route reads and writes — Álgebra básica for itself and for every
  olympiad course (`olympiad_grade`), None for a course with no route.
- **The endpoints.** The lesson, its events, its answers, the summary and the map ask
  `lesson_course` instead of comparing with Álgebra básica: None is 404 as before; otherwise every
  progress read and write uses the returned course, while `_path_access` (FR-010) checks the course
  opened and the response names it, so the screens stay in the olympiad course. The presentation
  band comes from the opened course's diagnostic. The teacher's view of a student's path does the
  same. No schema or frontend change: the screens pass the course they show.

## Out of scope

- A route of the olympiad's own, or lessons per grade.
- Moving progress already stored: there is none for an olympiad course — it is new.
