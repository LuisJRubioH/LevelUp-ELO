# Plan — spec 008, delivery RG: the 10.° course regrouped into its map

## Summary

`trigonometria` has carried one topic, «Trigonometría», for 103 items (104 with trig104), so one
rating stood for a whole school year. The 10.° map (Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md
§ 5, owner 2026-12-08) has four levels and six topics with closed lists of subtopics. RG moves each
item, and its two olympiad copies, to its topic once, in place, records that change as the one
exception to FR-011, splits the stored ratings with a repair, and renames the course «Trigonometría
y Geometría Analítica». Owner's decisions: Implementacion/DECISIONES_REAGRUPACION_10_11.md, D1 A,
D2 A, D3 (2026-12-09).

## Constitution Check (1.2.0)

| Principle | RG |
|---|---|
| Tests first (I) | every FR and US11 scenario has a test; the validator's map check failed on the 104 items before the bank was edited |
| Ratings (I, R15) | ratings stay keyed by (course, topic); nothing is rebuilt from attempts; the split is a repair run by the owner, not a start-up step (spec 002 FR-018) |
| Layers (II, R2) | the split's arithmetic is domain (`plan_topic_split`); the repositories only read and write rows |
| Dual database (IV, R1) | `split_topic_ratings` on both engines, the same public signature (`db_sync_check.py`); tests parametrised over both; no schema change, no `SCHEMA_VERSION` bump |
| Item bank (FR-011) | ids never change course; topics change only as recorded in `items/topic_regroups.json`, which the CI's manifest comparison reads |
| Production (VI) | no repair is run against production by an agent; it counts by default and writes only with `--apply` |

## Why in place, not new ids

New ids with the old ones retired is FR-011's way, but a template reads its items through the
filter that drops retired ones (`_items_from_template` → `get_items_from_db`): every template that
uses a trigonometry item, olympiad tests included, would lose it silently. It would also restart
each item's RD and split its attempt history across two ids. The topic is the only thing that
changes, and the manifest is what forbids it; so the manifest learns one recorded exception.

## Design

- **The map** (`src/domain/bank/mapa_10_11.py`): six topics, their closed subtopic lists,
  `map_problem`. The validator checks every item of `trigonometria` against it (FR-070).
- **The record** (`items/topic_regroups.json`): one regroup, `trigonometria-2026-12` — `from`
  «Trigonometría», `courses` [`olimpiada_10`, `olimpiada_11`, `trigonometria`], `topics` the six,
  `items` the 312 ids with their new topic. Outside `items/bank/`, so not in the bank fingerprint.
- **The rules** (`src/domain/bank/rules.py`): `regroups_problems` (FR-066), `regrouped_manifest`
  (FR-067), `is_allowed_change` read by `manifest_changes` (FR-068), `rating_splitting` (FR-069).
  `update_id_manifest.py` reads the record in both modes.
- **The bank**: topic and `subtopic` written from the builder's reviewed assignment; trig104 takes
  trig92's place. The olympiad banks regenerated (copies carry topic and subtopic).
- **The ratings** (`scripts/repairs/split_topic_ratings.py` → `split_topic_ratings`): per old row,
  one row per new topic the student lacks — same rating and RD within 30–350, origin
  `legacy_topic_row`, approximate, `legacy_source_key` «spec 008 RG split: Trigonometría» — then the
  old row archived (`merged_into` = the six topics as JSON) and deleted, in one transaction. The
  course rating (mean of topics) is unchanged.
- **The institutions' report** (`pensamiento.py`, spec 006 IF): the function and identity topics
  read as variational thinking, angles as metric, the rest spatial.

## Risks and rollout

- **One resync** at the first start after deploy (bank fingerprint and catalogue name change).
- **The repair runs right after the deploy**: `python scripts/repairs/split_topic_ratings.py`,
  then `--apply`. Until then a student's course rating still holds the old «Trigonometría» row,
  and an answer on a regrouped item rates its new topic from 1000 (FR-004); the repair leaves such
  a row as it is.
- **Templates and history**: untouched; no id changes.
- **An imported unseen question under «Trigonometría»** stays there (it is in no bank file).
- **Stacked on #198**: this pull request's base is that branch until it merges.
