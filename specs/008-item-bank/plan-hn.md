# Plan — spec 008, delivery HN: a story that ties the unit's stops

## Summary

The owner asked on 2026-12-19 whether 10.° and 11.° tell a story like 8.°'s Álgebra. They did not:
the world is drawn (EU, PU), but no conflict ties the stops, KatIA does not speak and no unit has
a guide or warm-up questions. The planner proposed a thread per course on the places of each unit's
pictures, and the owner approved the pilot, Trigonometry's unit 1 («el guion»), then asked to go on
(«Seguimos»). HN puts in Trigonometry's four units: each unit's story at the head of its scene
(FR-123), its closing once the unit is done (FR-124), and the course's six entry lessons told through
KatIA (FR-125).

## Constitution Check (1.2.0)

| Principle | HN |
|---|---|
| Tests first (I) | FR-123, FR-124 and US26-AS1 have an E2E test; FR-125 a unit test on the lesson files |
| Ratings (I, R15) | none moves: the warm-up questions are checked in the page and never stored |
| Layers (II, R2) | front end and lesson text only |
| Dual database (IV, R1) | no repository or schema change |
| Production (VI) | nothing to run |

## Design

- **Story** (FR-123, FR-124): `unitPortals.ts` holds each unit's story by `course/unit`;
  `UnitPortal.tsx` draws it above the cards and its closing below them when every step is done.
  `RouteMap.tsx` passes the unit's story to `UnitScene.tsx`.
- **Warm-up questions**: numeric («12», «12,0» and «12.0» are the same) or one choice, checked in
  the page; a wrong answer shows its hint.
- **Lessons** (FR-125): «La escena» of T10.A0, R0, O0, F0, I0 and G0 rewritten with KatIA and the
  guides (Rodrigo, Inés, Sofie, Jan); the stops after it are unchanged.
