# Plan — spec 008, delivery PU: a cover for each course and unit of the route

## Summary

On 2026-12-19 the owner asked the builder for the covers of 10.° and 11.°. They already existed:
the builder drew them on 2026-12-11 and 12 (`codex/011-katia-pilots`, prompts `08-trig10-…` and
`09-pc11-…`), and they were never published. She answered «Ponerlas en la app». PU serves the ten
pictures as WebP and shows them: the course cover at the head of the route map (FR-122), each
unit's picture at the head of its scene (FR-121).

## Constitution Check (1.2.0)

| Principle | PU |
|---|---|
| Tests first (I) | FR-121, FR-122 and US25-AS1 have an E2E test; the served-images test covers the new names |
| Ratings (I, R15) | none moves |
| Layers (II, R2) | front end only |
| Dual database (IV, R1) | no repository or schema change |
| Production (VI) | nothing to run |

## Design

- **Pictures**: the builder's PNGs, converted by `scripts/optimize_images.py --apply` (AGENTS.md
  D6), under `frontend/public/leccion/08-trig10/` and `…/09-pc11/`.
- **Names** (`unitImages.ts`): `COURSE_COVERS` by course id; `UNIT_IMAGES` by `course/unit`.
- **Scene** (FR-121): `UnitScene.tsx` takes the unit's picture and draws it at 16:7 above the
  unit's title.
- **Map** (FR-122): `RouteMap.tsx` draws the course's cover above the route's note.
