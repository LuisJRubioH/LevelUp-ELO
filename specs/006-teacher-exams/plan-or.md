# Plan — spec 006, delivery OR: a template's co-organisers

**Spec**: [spec.md](spec.md) § Deliveries, OR (US20; FR-112 … FR-116) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-05 · **Status**: for the owner's approval
(Clarifications, session 2026-12-05).

## Summary

- **Storage.** Schema 19, both engines, additive: `exam_template_organizers (template_id,
  teacher_id, added_by, added_at)`, PK on the pair, index on `teacher_id`. Repository methods:
  `list_template_organizers`, `add_template_organizers` (one transaction, a pair already there
  ignored), `remove_template_organizer`, `organized_template_ids`, `list_colleague_teachers`
  (approved, active, `role = 'teacher'`, `observer_institution IS NULL`).
- **Two checks in `api/routers/teacher.py`.** `_ensure_owns_template` (the author) keeps editing,
  rules, open questions, assignments, duplicating, archiving and the co-organisers.
  `_ensure_sees_template` (the author or a co-organiser) now guards the results, the open-answer
  queue, the classification, the record and the board; `_owned_answer` (photo, grade) accepts a
  co-organiser too, still 404 for anyone else. Every read keeps using the template's author's
  students (`template["teacher_id"]`), so a co-organiser sees exactly what the author sees.
- **Routes.** `GET /api/teacher/colleagues`; `GET /api/teacher/exam-templates/{id}/organizers`
  (author or co-organiser); `POST /api/teacher/exam-templates/organizers` `{template_ids,
  teacher_ids}` (author of every template; 422 for oneself, an observer, an unapproved or inactive
  account); `DELETE /api/teacher/exam-templates/{id}/organizers/{teacher_id}` (the author, or the
  co-organiser leaving). `GET /api/teacher/exam-templates` appends the co-organised templates with
  `role: "organizer"` and `author_name`. A duplicate copies the co-organisers.
- **Screen.** «Exámenes»: on the author's card, «Coorganizadores» opens
  `OrganizersDialog.tsx` (current ones with «Quitar», colleagues by name with a search, «Agregarlos
  también a» the author's other tests). A co-organised card shows «Coorganizas · de <autora>» and
  only Resultados, Clasificación, Revisar abiertas and «Dejar de coorganizar»; the previous-phase
  select lists only the author's own templates; the board picker lists both.

## Out of scope

- A co-organiser who edits or assigns; co-organisers chosen by the admin; the co-organised
  templates in the teacher's XLSX export or the institutions' report.
