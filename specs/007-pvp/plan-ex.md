# Plan — spec 007, delivery EX: the League's exhibition

**Spec**: [spec.md](spec.md) § Deliveries, EX (US8; FR-080 … FR-084) · **Branch**:
`claude/dazzling-mendel-uta2jw` · **Date**: 2026-12-03 · **Status**: for the owner's approval
(Clarifications, session 2026-12-03, delivery EX).

## Summary

- **Schema 17**: `pvp_exhibitions(id, course_id, teacher_id, title, starts_at, ends_at,
  created_at)` with an index on `(course_id, ends_at)`, additive on both engines
  (`_create_pvp_exhibitions`). Repositories: `create_pvp_exhibition`, `get_open_pvp_exhibition`,
  `list_pvp_exhibitions`, `close_pvp_exhibition` (each row says whether it is open, on the
  database's clock).
- **Domain**: `src/domain/pvp/exhibition.py` — `EXHIBITION_REASON`, `queue_key` (the exhibition's
  own queue), `valid_minutes`; `admission.may_meet(..., exhibition=True)` lets real students of any
  institutions meet, test users still apart.
- **Socket** (`api/websocket/pvp.py`): the first frame's `"exhibition": true` asks for the queue;
  with none open, 4415. The slot carries `exhibition` and its `queue_key`, used wherever the lobby
  is read or written; the entry skips the rating and institution refusals; `_find_place` looks in
  both queues for a resume; `_form_match` makes the match unrated with reason `exhibition` without
  reading the pair's day. The close is the unrated close of M (0 to both, no rating row touched).
- **API**: `POST/GET /api/teacher/league/exhibitions`, `DELETE /api/teacher/league/exhibitions/{id}`;
  `GET /api/student/league/exhibition?course_id=`.
- **Screens**: the League lobby offers an open exhibition («Jugar la exhibición») and tells the
  match does not count; the history and the result name the reason. The teacher's «Grupos» page
  opens the exhibition dialog (subject, name, minutes; the list with «Terminar»), fetched only when
  opened.

## Out of scope

- A spectator view of exhibition matches; exhibitions across subjects.
