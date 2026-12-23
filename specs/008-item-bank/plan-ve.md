# Plan — spec 008, delivery VE: a short step does not hold a student back

## Summary

The owner uses Oulad in her 10.° and 11.° classes of Trigonometry and Calculus from 2027-01-18,
30 to 40 students a group. A walk of both courses as a student on 2026-12-23 found 24 steps with
7 questions or fewer (16 of 30 in Trigonometry, 8 of 24 in Precálculo y cálculo). A student who
missed the first five answers of «Arco y sector» (6 items) needed 17 answers to complete it,
because the 70 % counts every answer; once every item was answered right in the session, practice
served the same item six times in a row. The step locks the rest of its unit (FR-117), so one slow
start holds the student for the period. The owner chose «Las dos»: this rule now, and new
questions for these steps in a later delivery.

## Constitution Check (1.2.0)

| Principle | VE |
|---|---|
| Tests first (I) | FR-128, FR-129 and US27 have tests, written to fail on the unchanged code |
| Ratings (I, R15) | none moves: the rule reads answers and the rotation only narrows the pool |
| Layers (II, R2) | the run is domain (`best_run`, pure); the service asks the repository for the order |
| Dual database (IV, R1) | one read on both engines, same signature, `@_read_only`; no schema change |
| Production (VI) | nothing to run; a step done before stays done, since the 70 % rule stays |

## Design

- **Run** (FR-128): `best_run` counts the most right answers in any 5 in a row; `route_steps`
  takes `runs` per (topic, subtopic) and completes a step at `DONE_RUN` = 4, beside the old share.
  `_course_route` builds the runs from `get_subtopic_answer_sequence`, the student's valid answers
  of the course with a subtopic, oldest first (timestamp, then id).
- **Rotation** (FR-129): only on the fallback of `get_next_question` — no item unseen, out of its
  wait or not yet right in the session — and only when the pool was narrowed to a subtopic, the
  candidates lose the items of the last three answers to that subtopic (one fewer than the
  candidates when they are three or fewer), never all of them. Practice by topic and every other
  course keep spec 001's selection unchanged.
- **New questions**: not in VE. The owner reviews them before they go in.
