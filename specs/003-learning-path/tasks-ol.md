# Tasks — spec 003, delivery OL (the olympiad courses share the Colegio route)

**Plan**: [plan-ol.md](plan-ol.md). FR-066 is `[CHANGE]`; the A and L1 … L6 pins stay green.

## Phase 1 — Tests first (each failed on the code before it but the 404 guard, which held)

- [x] T001 [US9-AS1, US9-AS2, FR-066] `tests/integration/test_spec003_ol_shared_route.py` (both
  engines): the olympiad map lists the route; progress made from the olympiad is stored once as
  Álgebra básica's and shows in both; a student enrolled only in Álgebra básica is refused in the
  olympiad course; a course with no route is 404; the teacher reads the same path.

## Phase 2 — Implementation

- [x] T002 `src/domain/learning/prealgebra.py`: `lesson_course`.
- [x] T003 `api/routers/student.py` (lesson, events, interactions, summary, map) and
  `api/routers/teacher.py` (the student's path): progress through `lesson_course`, access over the
  course opened.

## Phase 3 — Close OL

- [x] T004 Traceability: US9-AS1, US9-AS2 and FR-066 filled; OL `closed`; `AGENTS.md`. Checks: the
  suite on both engines and `check_traceability.py`.
