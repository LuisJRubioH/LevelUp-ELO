# Plan — spec 006, delivery AC: the records

**Spec**: [spec.md](spec.md) § Deliveries, AC (US17; FR-099 … FR-102) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-02 · **Status**: for the owner's approval
(Clarifications, session 2026-12-02, delivery AC).

## Summary

- **Schema 16**: `exam_sessions.ran_out` (0), additive on both engines (`_add_exam_ran_out`);
  `complete_active_exam_session` writes it from the result, `get_exam_template_responses` reads it,
  `graded_attempts` carries it on each attempt.
- **Domain**: `src/domain/exams/record.py::record` — columns (the identification only when given),
  rows of cells from the classification, notes (pending, sent when the time ran out, grades set by
  hand), the rules line, whether it is a draft.
- **API**: `api/exam_record.py` — `build_record` (identifications from `get_accounts_admin` for the
  admin), `record_xlsx` (openpyxl), `record_pdf` (PyMuPDF's Story, A4 landscape, signatures).
  `GET /api/teacher/exam-templates/{id}/record?format=pdf|xlsx`; `GET /api/admin/exam-templates`
  and `GET /api/admin/exam-templates/{id}/record?format=…`.
- **Screens**: «Acta PDF» / «Acta Excel» in the teacher's classification drawer; the admin's
  «Actas» page lists the tests with a search and the two downloads.

## Out of scope

- Signing inside the platform; a record across several tests.
