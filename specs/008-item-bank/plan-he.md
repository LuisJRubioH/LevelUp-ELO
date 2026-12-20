# Plan — spec 008, delivery HE: the story of both statistics courses

## Summary

After HP (Precálculo), the owner said «sigue» on 2026-12-20: the two statistics courses, in one pull
request, as the proposal planned. HE writes their eight units on HN's portal with the thread «la
casa de los registros», tells their eight entry lessons through KatIA and the guides (FR-127), and
opens each unit's scene with its KatIA picture, which the statistics units had but did not show
(FR-121). The screen does not change.

## Constitution Check (1.2.0)

| Principle | HE |
|---|---|
| Tests first (I) | FR-127 has a unit test on the lesson files and an E2E test on a unit's story and picture |
| Ratings (I, R15) | none moves: the warm-up questions are checked in the page and never stored |
| Layers (II, R2) | front-end data and lesson text only |
| Dual database (IV, R1) | no repository or schema change |
| Production (VI) | nothing to run |

## Design

- **Stories**: `estadistica_10/N1` … `N4` and `estadistica_11/N1` … `N4` in `unitPortals.ts`, on the
  places of each unit's picture: the records office (Sam), the tailor's room (Clara), the rooftop
  observatory (Félix), the interrupted game (Bruno); the hospital's records office (Agnes), the
  printing house (Pip), the pin board (Otto), the garden shed of heights (Rosa).
- **Pictures**: the eight `e10-n*` and `e11-n*` KatIA pictures in `unitImages.ts`.
- **Lessons**: «La escena» of the eight entry lessons rewritten with KatIA and the guides; their
  history stays (Literary Digest, Quetelet, Tukey, Pascal and Fermat, Lind and Nightingale, Leibniz,
  Bayes, Galton).
