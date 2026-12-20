# Plan — spec 008, delivery HP: the story of Precálculo y cálculo

## Summary

HN put in the story of Trigonometry's four units (owner, 2026-12-19 and 2026-12-20). On 2026-12-20
the owner chose to go on with Precálculo y cálculo («Seguir con Precálculo»). HP writes its four
units on HN's portal, with the thread of the owner's proposal («dos escritorios, una curva»), and
tells its five entry lessons through KatIA and the guides (FR-126). The screen does not change.

## Constitution Check (1.2.0)

| Principle | HP |
|---|---|
| Tests first (I) | FR-126 has a unit test on the lesson files and an E2E test on a unit's story |
| Ratings (I, R15) | none moves: the warm-up questions are checked in the page and never stored |
| Layers (II, R2) | front-end data and lesson text only |
| Dual database (IV, R1) | no repository or schema change |
| Production (VI) | nothing to run |

## Design

- **Stories**: four entries `precalculo_calculo/N1` … `N4` in `unitPortals.ts`, on the places of
  each unit's picture: Tobías's workshop in London, 1673 (a dial stuck between two marks); Hanna's
  two grids (one spiral, two rules); Martha's farm in 1665 (halving without end); Lotte's study at
  dawn (the speed of an instant and the line that touches the ellipse brought from Praga).
- **Lessons**: «La escena» of C11.F0, L0, D0 and P0 rewritten with KatIA and the guides; C11.R0
  gets one. Their history stays (Leibniz and *functio*, Newton in Woolsthorpe, $dy/dx$, Fermat).
