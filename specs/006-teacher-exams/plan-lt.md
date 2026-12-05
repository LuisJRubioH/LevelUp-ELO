# Plan — spec 006, delivery LT: the exam load rehearsal

**Spec**: [spec.md](spec.md) § Deliveries, LT (US22; FR-123 … FR-127) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-05 · **Status**: for the owner's approval
(Clarifications, session 2026-12-05, delivery LT).

## Summary

- **One script, no change to the product.** `scripts/load_test_exam.py`, three commands:
  `prepare` (FR-124), `run` (FR-125, FR-126) and `local` (FR-127). No schema, route or screen
  changes; it uses the API as the screens do.
- **The guard** (`refuse_target`, FR-123): production's API host and any `*.vercel.app` are refused
  first; `localhost` needs nothing; any other host must be typed in `--confirm`. `prepare` and
  `run` call it before any request; the plan file carries its `base_url`, so `run` checks it again.
- **prepare** (sync `httpx.Client`): admin sign-in (`LOAD_ADMIN_USER`, `LOAD_ADMIN_PASSWORD`);
  `POST /api/admin/teachers` and the teacher's password change; `POST /api/admin/teachers/{id}/
  groups/batch` (spec 009 GB); the import's preview, confirmation and polling (spec 009 I1) with a
  CSV in the form's columns; `GET /api/teacher/items`, `POST /api/teacher/exam-templates` (items
  spread over difficulty, `draw_count`, a short and a procedure question, two attempts) and its
  assignment to the groups until the accounts expire.
- **run** (asyncio, one `httpx.AsyncClient` per student, so cookies stay apart): starts spread over
  `--ramp`; sign-in with retries on 429; `GET /exam/pending`, `POST /exam/start`, `PUT
  /exam/saved-answer` per item after `--think`, a drop and resume for `--resume-share`, `PUT
  /exam/saved-open-answer`, `POST /exam/open-photo` (a noise JPEG of `--photo-kb`), `POST
  /exam/submit`; `/api/health` every 5 s. A `Recorder` keeps (step, status, seconds);
  `summarize` gives percentiles (nearest rank) and the verdict (`P95_BOUNDS`).
- **local**: a uvicorn subprocess of this checkout on a free port, `ENVIRONMENT=development`, a
  random admin password, no AI key, on a new SQLite file or a new database created beside the
  local PostgreSQL (needs `CREATEDB`) and dropped at the end.
- **Tests**: the pure parts (guard, report, invented data) as unit tests; `prepare` and `run`
  against the app in process (TestClient, `httpx.ASGITransport`) on both engines; `local` as a
  subprocess with three students.

## Measured on this machine (2026-12-05, development container, not Render)

- PostgreSQL local, 300 students, 60 s ramp, 1–3 s thinking: 7,885 requests in 114 s, all
  answered; p95 of saving an answer 0.53 s, of submitting 1.36 s; verdict passed.
- PostgreSQL local, 350 students in 30 s: 116 sign-ins refused by the global limit (300 a minute)
  and retried, everyone submitted; p95 of saving 1.6 s — over its bound on one machine that also
  runs the 350 clients.

## Out of scope

- The browser, the League's sockets, the teacher's screens during the test, and providing the
  rehearsal deployment.
