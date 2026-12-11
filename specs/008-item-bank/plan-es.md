# Plan — spec 008, delivery ES: Estadística 10.° and 11.°

## Summary

The 10.° and 11.° curricula keep statistics apart (map [S4]); no course held it. ES opens two
Colegio courses on the closed lists of `Implementacion/MAPA_ESTADISTICA_10_11.md`, copies the 107
fitting items of `saber11_matematicas` and `probabilidad`, writes the 103 the map lists as missing plus 29 non-routine ones,
and adds one ficha per subtopic. Both banks are a generator's output, as TG, PC and SM.

## Constitution Check (1.2.0)

| Principle | ES |
|---|---|
| Tests first (I) | every FR and US23 scenario has a test (`tests/unit/scripts/test_spec008_es_bank.py`) |
| Ratings (I, R15) | new courses and items only: no stored rating moves; the source courses keep their items |
| Layers (II, R2) | composition is domain (`estadistica.py`, pure); the script reads and writes files |
| Dual database (IV, R1) | no repository or schema change: the sync stores the new courses |
| Item bank (FR-011) | no id changes course: copies get new ids `ES<g>-<source id>` |
| Production (VI) | nothing to run: the first start after the deploy resyncs |

## Design

- **Closed lists**: `ESTADISTICA_10_TOPICS` / `ESTADISTICA_11_TOPICS` in `mapa_10_11.py`; map ids
  E10.{M,C,D,P}n and E11.{E,T,P,R}n resolve through `estadistica.subtopic_of`.
- **Copies**: `copias.json` maps a source id to its course, map id and demand; the copy keeps
  statement, options, key, difficulty and image.
- **New questions**: the 10.°–11.° map's template (`nuevos_10_11`), images WebP under
  `items/assets/estadistica/`.
- **Fichas**: `fichas.py` accepts the ids E10/E11 and the two course names; the errors join the
  catalogue `catalogo_errores_10_11.json`.
- **Route** (FR-109): `parse_route(text, STATISTICS_SECTIONS)` reads the statistics map's § 3,
  same shape as the other map's; `api/ruta.py` merges both maps and lists the two courses in
  `ROUTE_COURSES`. No screen change: the course map draws the trail whenever the API sends one.
- **Routine** (FR-110): 29 more new questions, none routine, where the copies passed half.
