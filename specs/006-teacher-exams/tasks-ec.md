# Tasks — spec 006, delivery EC (the class rehearsal)

**Plan**: [plan-ec.md](plan-ec.md). FR-133 … FR-135 are `[CHANGE]`.

## Found while implementing

- FR-041's list changed: the C1 tests that pinned «a low rating flags» are flipped explicitly —
  `test_attention_needs_a_low_rating_or_low_accuracy_with_attempts` becomes
  `test_attention_is_no_answer_or_low_accuracy_over_enough_answers`, and
  `test_the_summary_comes_from_the_server` now expects the four students with no answer flagged as
  inactive.

## Phase 1 — Tests first (fail on the unchanged code)

- [x] T001 `tests/unit/domain/test_spec006_console.py`: the three reasons and their order, the
  rating alone and too few answers flag nobody, a group judges its own course's step (FR-133,
  FR-134; US24-AS1, US24-AS2).
- [x] T002 `tests/integration/test_spec006_ec_console.py` (both engines): the stuck and the
  inactive student on the dashboard and in the group's figures; the group's steps mark the stuck
  one; the time of the last answer (FR-133 … FR-135; US24-AS1 … AS3).
- [x] T003 `frontend/e2e/spec006-ec-console.spec.ts`: the reasons in words, the time, the group's
  «Trabado», the dashboard asked again after a minute (FR-133 … FR-135).

## Phase 2 — Implementation

- [x] T004 `src/domain/elo/console.py`: `_attention`, `attention_reasons`, the constants.
- [x] T005 `api/routers/teacher.py`: `_stuck_step`, `_stuck_steps`, the dashboard's entries and the
  group's steps; `api/schemas/teacher.py` `GroupRouteStudent.stuck`.
- [x] T006 Both repositories: `last_answer_at`; `times.py`.
- [x] T007 `frontend`: types, the dashboard's flags and time, refresh, the group's «Trabado».

## Phase 3 — Traceability

- [x] T008 Spec rows for US24-AS1 … AS3 and FR-133 … FR-135; FR-041's row names the flipped test;
  delivery EC closed.
