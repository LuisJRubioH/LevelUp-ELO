# Plan — spec 006, delivery IF: the institutions' report

**Spec**: [spec.md](spec.md) § Deliveries, IF (US18; FR-103 … FR-106) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-02 · **Status**: for the owner's approval
(Clarifications, session 2026-12-02, delivery IF).

## Summary

- **No schema change.** `list_group_students_activity` (both repositories) adds `active_days`, the
  distinct days with practice in the window.
- **Domain**: `src/domain/bank/pensamiento.py::pensamiento_of` — the table from topic to thinking;
  `src/domain/exams/report.py` — `item_meta` (P1…, topic, thinking, level by thirds),
  `compare_results` (share right per thinking and per question, institution and municipality),
  `mean`.
- **API**: `api/institution_report.py` — the institution's groups (only the teacher's for a
  teacher), its tests (`list_templates_for_groups`, not archived nor practice), each test's section
  from `graded_attempts` over every assigned student, the usage rows; `report_xlsx` (Resumen,
  Preguntas, Uso) and `report_pdf` (`api/pdf_render.py::html_pdf`, shared with the records).
  `GET /api/teacher/institutions`, `GET /api/teacher/institution-report?institution=…&format=`,
  `GET /api/observer/report`.
- **Screens**: «Informe por institución» on the teacher's export page; the observer's «Informe» tab
  and a «Días con práctica» column in its participation.

## Out of scope

- A thinking recorded per item in the bank (a spec 008 amendment); a report across municipalities.
