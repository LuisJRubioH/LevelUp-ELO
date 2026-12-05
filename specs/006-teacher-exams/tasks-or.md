# Tasks — spec 006, delivery OR (a template's co-organisers)

**Plan**: [plan-or.md](plan-or.md). FR-112 … FR-116 are `[CHANGE]`; every earlier delivery's pins
stay green.

## Phase 1 — Tests first (each fails on the code before it)

- [x] T001 [US20-AS1 … AS3, FR-112 … FR-116] `tests/integration/test_spec006_or_organizers.py`
  (both engines): adding to several templates, who can be added, the co-organiser's list, a
  duplicate; grading and reading as a co-organiser, every edit refused, a stranger refused;
  removing and leaving.
- [x] T002 [US20-AS1, US20-AS3, FR-112, FR-114] `frontend/e2e/spec006-or-organizers.spec.ts`: the
  author's dialog; the co-organiser's card.

## Phase 2 — Implementation

- [x] T003 Schema 19 in both repositories (`_create_exam_template_organizers`), `SCHEMA_VERSION`
  and the digest; the five repository methods; `db_sync_check.py`.
- [x] T004 `api/routers/teacher.py`: `_ensure_sees_template` on the reading and grading routes, the
  four routes, the list and the duplicate; `api/schemas/teacher.py`.
- [x] T005 `frontend/src/pages/Teacher/OrganizersDialog.tsx`, the card in `Exams.tsx`,
  `teacherApi`.

## Phase 3 — Close OR

- [x] T006 Traceability: US20-AS1 … AS3 and FR-112 … FR-116 filled; OR `closed`; `AGENTS.md`;
  `docs/guia-docente.md`. Checks: the suite on both engines, `check_traceability.py`, black (CI's
  version), flake8, the frontend build and e2e.
