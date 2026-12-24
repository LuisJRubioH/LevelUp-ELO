# Plan — spec 008, delivery PD: the teacher sees the steps of the route

## Summary

The owner teaches Trigonometría and Precálculo y cálculo with the 10.° and 11.° route from
2027-01-18, 30 to 40 students a group. Her console showed the learning path only for Preálgebra
and the olympiads (spec 003 L4): for a route course she read ratings, accuracy and «Por subtema»,
never a step. She asked for it on 2026-12-23 («Sí, prepáralo»), with the step sheet's rule text,
which still named only the 70 % rule after delivery VE.

## Constitution Check (1.2.0)

| Principle | PD |
|---|---|
| Tests first (I) | FR-131, FR-132, FR-133 and US29 have tests, written to fail on the unchanged code |
| Ratings (I, R15, III) | none moves and none is computed: the route reads answers, as the student's map does |
| Layers (II, R2) | the routers compose; the route is `route_steps` (domain, pure) through `_course_route` |
| Dual database (IV, R1) | no new read: the reads of the student's map and of the dashboard, on both engines |
| Production (VI) | nothing to run; two read-only endpoints and two sections |

## Design

- **A student's route** (FR-131): `GET /api/teacher/student/{id}/route/{course}` — the teacher's
  student (`_require_teacher_student`, as the learning path), a course `route_of` knows, the rows
  of `_course_route` with the student's id (the same states the map shows), cut to unit, title,
  kind, answers, right answers and state, and the count of completed steps.
- **A group's route** (FR-132): `GET /api/teacher/groups/{id}/route` — a group of the teacher
  whose course has a route; its students are the dashboard's links to it
  (`get_teacher_student_links`), named as the dashboard names them; the course's items are read
  once for the group; per student the completed steps and the current step's title, per step the
  students who completed it and who are on it.
- **Screens**: «Pasos del mapa» in the student's panel of the dashboard (under the learning path;
  by unit, state and right answers of all) and in a group's panel of «Grupos» (before the roster;
  where the group is, then each student, those behind first). Both hide on a 404 or a body that
  is not a route.
- **Rule text** (FR-133): `courseMap.route.doneRule` in both languages names the run of FR-128 and
  the share of FR-094; a unit test reads them against the domain's constants.
