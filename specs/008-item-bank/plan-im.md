# Plan — spec 008, delivery IM: the committee's unseen questions, imported by the admin

**Spec**: [spec.md](spec.md) § Deliveries, IM (US8; FR-050 … FR-055) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-03 · **Status**: for the owner's approval
(Clarifications, session 2026-12-03).

## Summary

- **Reading the file (FR-050 … FR-052).** `src/domain/bank/item_import.py` (pure): `file_items`
  takes a list or `{"items": [...]}`; `import_plan` gives one row per question — `create`,
  `exists` or `error` with the reason — from the images sent, those that could not be read and the
  ids already stored. The checks are the bank's own where one exists (`difficulty_problem`,
  FR-010). The id is `OLI<g>-IN-` and ten hex digits of a hash of the grade, the statement and the
  options with their spacing normalised: the same question again is `exists`, never a duplicate;
  the `IN-` keeps it apart from a generated copy's `OLI<g>-<source id>`.
- **Storing (FR-053, FR-054).** Schema 18, both engines, additive: `items.imported_at`,
  `items.imported_by`; table `imported_item_images (token, item_id, content_type, data, created_at)`.
  `import_reserved_items` inserts the new questions and their images in one transaction
  (`INSERT … OR IGNORE` / `ON CONFLICT DO NOTHING`, so a race with another import stores each id
  once) with `reserved_at`, `imported_at`, `imported_by` and `bank_difficulty` = the committee's
  difficulty, so a later calibration has its starting value recorded (FR-031). An image is
  converted by Pillow to WebP quality 90, at most 1600 px (D6), its token the first 32 hex digits
  of its SHA-256 — the same figure twice is stored once — and its `image_url` is
  `api/item-images/<token>`, which `resolveImageUrl` prefixes as any relative image.
- **The API.** `api/routers/item_import.py`: `POST /api/admin/items/import` (multipart: `file`,
  `images[]`, `apply`) answers the review, or with `apply` and no error stores; `GET
  /api/admin/items/imported` lists without `correct_option`; `PUT
  /api/admin/items/imported/{id}/retired` retires or serves again, 404 for a bank item. `GET
  /api/item-images/{token}` is public as `/items/images` is (an `<img>` sends no token), cacheable
  for a year since a token never changes, and not rate limited: a whole room answers the final from
  one address. Limits: a 5 MB file, 1,500 questions, 400 images of 5 MB and 25 Mpx each.
- **What leaves them alone.** The bank sync updates only ids in bank files; `retire_orphan_items`
  now skips `imported_at IS NOT NULL` (FR-055). Serving reads are unchanged: an imported question is
  a reserved item (FR-035), so only a template serves it.
- **The screen.** `frontend/src/pages/Admin/Items.tsx`, «Preguntas inéditas» in the admin's menu:
  the JSON and the images, «Revisar», the counts and each row (errors first when there are any),
  «Importar N preguntas» enabled only with no error, the file's format with an example, and the
  imported questions by course with «Retirar» / «Volver a servir».

## Decisions

- **O-IM1 — Database, not repository.** The questions are the committee's and change on its
  calendar; writing them to `items/source/olimpiada/` would need a developer and a deploy for each
  round. The cost: they are not in the id manifest and a database restored from scratch does not
  have them — the committee keeps its file, and importing it again restores them with the same ids.
- **O-IM2 — No edit in place.** A wrong question is retired and imported corrected (a new id): an
  attempt keeps the text its student saw.
- **O-IM3 — All or nothing.** One error stops the whole import, so the committee fixes its file
  once and the database never holds half of a round.

## Out of scope

- Writing and choosing the questions (the committee); which enter each test (the teacher's
  template, spec 006).
- A question with an open answer: the open questions are a template's (spec 006 AB).
