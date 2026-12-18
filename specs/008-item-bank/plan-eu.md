# Plan — spec 008, delivery EU: a scene per unit that opens as the student walks

## Summary

The owner asked on 2026-12-18 whether the 10.° and 11.° maps had copied 8.°'s main scene, where
every stop has its own picture and opens as the student advances. They had not: the route of RM
never locked (FR-094) and drew no picture per step. She chose that the stops lock as in 8.°. EU
locks the route within each unit (FR-117), refuses a locked step in the API (FR-118) and gives each
unit a scene with a card per step (FR-119, FR-120). The 11 drawings of unit 1 of Trigonometry
(encargo 15) come in now; the other 72 (encargo 16) join `sceneImages.ts` when they arrive.

## Constitution Check (1.2.0)

| Principle | EU |
|---|---|
| Tests first (I) | every FR-117 … FR-120 and US24 scenario has a test; RM's tests that pinned «nothing locked» now pin the lock |
| Ratings (I, R15) | none moves: the lock reads answers, it writes nothing |
| Layers (II, R2) | the rule is domain (`route_steps`, pure); the router only asks it and answers 403 |
| Dual database (IV, R1) | no repository or schema change; the API tests run on both engines |
| Production (VI) | nothing to run; a student's done steps stay done the day of the deploy |

## Design

- **Lock** (FR-117): `route_steps` marks a step not done `blocked` unless it is the first shown
  of its unit or the step shown before it in the unit is done. The first not done is still
  `current` and is never blocked. Units open on their own: they are the school's terms, and a
  class on unit 3 is not held by unit 1.
- **Refusal** (FR-118): `_refuse_locked_step` builds the student's route (`_course_route`) and
  answers 403 for a blocked step: next-question with a subtopic, the lesson and its «leída».
- **Scene** (FR-119): the banner of `RouteMap.tsx` is a button that opens `UnitScene.tsx` in the
  sheet layer; a blocked node shows a lock and is disabled.
- **Pictures** (FR-120): `sceneImages.ts` maps a map id to a served picture; the pilot's PNGs are
  WebP at 960×640 under `frontend/public/leccion/escenas-10-11/`.
