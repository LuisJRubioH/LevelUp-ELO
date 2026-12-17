# KatIA lesson art — 2026-12-13

This delivery prepares eleven previously missing entry-lesson headers and repairs
the shawl in the Statistics cover and eight Statistics entry scenes. It changes
served art only: no application code, lesson text, item bank, spec or checker.

## Owner's final shawl instruction

The plum shawl is one complete garment, tied by its own two corners in a real
cloth knot at centre front. It rests on the shoulders and upper arms. A raised
arm lifts the cloth naturally, with folds and one continuous free lower hem.
The forearm emerges below that edge, through no slit or artificial armhole.
The shoulder and upper arm may be covered; they remain mechanical underneath.

This instruction supersedes the earlier interpretation that the entire metal
shoulder must remain bare. The one-sided half-shawl and the version where the
arm pierced the cloth were rejected and are not delivered. The final edits keep
the existing faces, standard medium adult builds, period dresses, hand actions,
teaching objects, diagrams and backgrounds. The Statistics cover and raised-arm
scenes were checked particularly for cloth-over-arm occlusion.

## Files and provenance

- Nine native PNGs and nine matching exact edit prompts live in this folder.
- Nine matching WebP replacements are prepared under
  `frontend/public/leccion/10-estadistica/`, including the shared `e-00` cover.
- Six Trigonometry headers are prepared under `frontend/public/leccion/08-trig10/`.
- Five Precalculus headers are prepared under `frontend/public/leccion/09-pc11/`.
- `manifest.json` records all twenty served paths, source and output hashes,
  dimensions, reference roles, attempt counts and source-branch provenance.
  Its `exact_prompt` fields retain the actual tool inputs, including incidental
  end-of-line spaces; the readable `.txt` copies normalize those spaces for Git.

The eleven entry headers were already generated and reviewed on
`codex/011-katia-pilots`, commit `3e82c6f1ac8e02ba3a34cde82b28872bb3bace03`:
nine in `2026-12-12-lecciones-de-entrada/`, plus `c11-r0-baul-katia` and
`c11-l0-infinitesimal-katia` in `2026-12-11-mundos-fase-1/`. Their approved female
wardrobe is retained rather than the older male-clothing descriptions repeated
in the new handoff. Only C11.L0 contains permitted writing: `0,999…`.

All twenty WebP exports use the unchanged repository converter
`scripts/optimize_images.py::convert` (quality 90, method 6). Dimensions are
preserved; the nine new PNGs match the image tool's native bytes. Previous source
art stays unchanged on its original branch; old served Statistics versions stay
in Git history. No rejected generation is copied into this delivery.

## Verification

- `tests/unit/test_served_images.py` and
  `tests/unit/domain/test_spec008_le_lecciones.py`: **19 passed**.
- All twenty prepared WebPs return HTTP 200 with `image/webp` from the local
  static-file handler; each hash and decoded dimension matches the manifest.
- The actual `api.fichas.lessons()` reader retains one opening image in each of
  the **19 entry lessons**, including all eleven newly supplied headers.
- Largest served file: **519,938 bytes**, below the 1 MB limit.
- Frontend build and full-suite outcomes are recorded in the delivery commit.

The final frontend build passed. The full required suite completed with
**2,901 passed, 703 skipped and 2 failed** in 2,685.74 seconds. Both failures
are in the existing `test_spec006_lt_load_rehearsal.py`: preparation produced
access date `2026-12-16` while the test expected `2026-12-15`, and the local
server's health p95 was 4.468 seconds against a 1.0-second limit. All three
invented rehearsal students submitted successfully. No server/test code was
changed and this delivery does not claim that the whole suite is green.

The branch is `codex/katia-lessons-dec13`, based on main at `fdb3e90a`.
Assets are prepared for owner/planner review; the constructor has not merged
them to main or deployed them.
