# Feature Specification: ELO Engine

**Feature Branch**: `001-elo-engine`
**Created**: 2026-10-05
**Status**: Draft (as-is, brownfield)
**Input**: Reverse-engineered from the code on `main @ cf88c55` and `docs/sdd/elo-survey.md`.
Describes how a student's rating is created, updated and read, how items self-calibrate, how the
next practice item is chosen, and every path that writes a rating.

**Outcome served** (constitution VIII): the rating is how Oulad decides what a student practises
next and how a teacher reads a student's level. If it is wrong, students get items that are too
easy or too hard and teachers act on false information.

## Code Scope *(mandatory)*

The code whose behaviour this spec defines. A pull request that changes any of these paths, or a
test file cited in § Traceability, is a code change for this spec whatever its branch, and the
traceability check (`scripts/check_traceability.py`) then rejects this spec's `PENDING` rows. An
entry ending in `/` covers everything below it.

- `src/domain/elo/` — rating formulas, aggregation, ranks, reconciliation
- `src/domain/selector/` — item selection
- `src/domain/entities.py` — levels, blocks and the catalogue rule
- `src/domain/invitations.py` — single-use invitations: token, normalisation, states (delivery INV)
- `src/domain/procedures.py` — what an uploaded procedure file is (block 7)
- `src/application/interfaces/repositories.py`
- `src/application/services/student_service.py`
- `src/application/services/rating_read_service.py`
- `src/application/services/teacher_service.py`
- `src/infrastructure/persistence/` — both repositories: rating writers, schema, reconciliation
- `src/interface/streamlit/` — V1's rating writer and rating screens
- `scripts/migrate.py` — runs the bootstrap and the reconciliation
- `api/routers/student.py`
- `api/routers/teacher.py`
- `api/routers/meta.py`
- `api/schemas/auth.py` — registration: Semillero requires a grade
- `api/schemas/student.py`
- `api/schemas/teacher.py` — groups and their invitations (delivery INV)
- `api/websocket/pvp.py`
- `frontend/src/api/student.ts`
- `frontend/src/api/teacher.ts`
- `frontend/src/components/ELO/`
- `frontend/src/components/Course/CourseRail.tsx`
- `frontend/src/hooks/useStudentSession.ts`
- `frontend/src/hooks/usePvpMatch.ts`
- `frontend/src/stores/practiceStore.ts`
- `frontend/src/pages/Home.tsx`
- `frontend/src/pages/Student/Practice.tsx`
- `frontend/src/pages/Student/CourseEntry.tsx`
- `frontend/src/pages/Student/CourseMap.tsx`
- `frontend/src/pages/Student/Stats.tsx`
- `frontend/src/pages/Student/League.tsx`
- `frontend/src/pages/Student/Exam.tsx`
- `frontend/src/pages/Student/Courses.tsx` — catalogue, invited courses, the grade notice
- `frontend/src/pages/Teacher/Dashboard.tsx`
- `frontend/src/pages/Teacher/Groups.tsx`
- `frontend/src/pages/Teacher/Procedures.tsx` — the rating effect a grade shows; a review the student replaced (block 7)
- `frontend/src/pages/Student/Feedback.tsx` — the rating effect a grade shows (block 7)
- `frontend/src/pages/Student/ProcedureUpload.tsx` — the copy result and the refusals (block 7)
- `frontend/src/components/Procedure/ProcedureSection.tsx` — the same, from practice (block 7)

## Deliveries *(this spec is delivered in steps since 2026-10-13)*

Constitution 1.1.0, § Governance: `PENDING` is allowed only in rows of an open delivery; the pull
request that completes a delivery marks it closed and fills all its rows.

| Delivery | Content | State |
|---|---|---|
| **UZ** | The correct answer after a practice answer (the team's teacher, 2026-12-28: «mostremos la respuesta correcta antes de pasar a la siguiente», after a design critique found that a missed question showed only «Incorrecto» and the rating's drop; she then approved a sketch and said «Pasarlo al código»): once the student answered, the answer's response names the item's correct option, right or wrong, and practice shows it before the next question; exams never send it, and an item reserved for a teacher's template never reveals it | closed |
| **UK** | The calibration safety net before class (the team's teacher, 2026-12-26: «no quiero quemar a mis testers. Necesito que las preguntas a las que se enfrenten tengan al menos un mínimo de calibración»; in the semillero trial questions shown as easy were too hard, and students stopped using the app; she chose «Las dos cosas»: this net and a review of the bank values): a real student's answer moves a new item faster and shrinks its uncertainty, test accounts never move or calibrate an item, and a student whose rating is still uncertain is served easier items | closed |
| **UF** | A fix from the screens inventory before class (the team's teacher, 2026-12-26: «Arreglarlos ya»): the diagnostic offers one way to pass a question, «No lo sé», instead of a «Saltar» that did exactly the same | closed |
| **UD** | The groups screen's invitations (the team's teacher, 2026-12-26: «ataquemos el funcionamiento», the working part of the screens inventory before class, its look left for the redesign): every unused code is copied at once and a code is revoked only after asking; a group shows its course's name and a new group opens where its invitations are made | closed |
| **UE** | The diagnostic in class (the team's teacher, 2026-12-26: «ataquemos el funcionamiento», the working part of the screens inventory before class, its look left for the redesign): leaving it under way asks first, and a failed load offers to retry or go back | closed |
| **UG** | The courses and feedback screens (the team's teacher, 2026-12-26: «ataquemos el funcionamiento», the working part of the screens inventory before class, its look left for the redesign): a course is named by its name and only the pressed button waits; the feedback screen's error carries its retry | closed |
| **UL** | What the public page says before class (the team's teacher, 2026-12-26, notes on the page's brief: «vamos a actualizar estas cifras», «vamos a ocultar esto de los concursos temporalmente»): the question count is the bank's on 2026-12-26 without «calibradas», and the public contests (DIAN, SENA) are neither named on the public page nor offered when signing up | closed |
| **UA** | Contrast and accessibility of the public page, the first round of its redesign (the team's teacher, 2026-12-26, «Preparar la PR», after ranking the course's design principles and finding contrast and accessibility the one the page broke most): secondary text and accents meet 4.5:1 in both themes, no text below 10 px, less motion when asked, and the language switch says which language is chosen | closed |
| **UJ** | Hierarchy on the public page, the second round of its redesign (the team's teacher, 2026-12-26, «Sigue con las tres»): one accent, the brand's violet #6C63FF; the turquoise and its glow leave | closed |
| **UN** | Consistency on the public page, the third round of its redesign (the team's teacher, 2026-12-26, «Sigue con las tres»): the same action keeps one name, «Crear cuenta», wherever it appears | closed |
| **UT** | Typography on the public page, the fourth round of its redesign (the team's teacher, 2026-12-26, «Sigue con las tres»): a fixed catalogue of type sizes instead of 19 | closed |
| **UV** | Space on the public page, the fifth round of its redesign (the team's teacher, 2026-12-27, «Pon el horario ya»): the support hours in the footer; the PQRS channel waits for the team | closed |
| **UC** | The courses screen before class (the team's teacher, 2026-12-23: «Todos», approving the screens review before Oulad is used in class from 2027-01-18): it opens on the student's enrolments when they have one, and leaving a course asks first and is never offered for the course of their group | closed |
| **S1** | The rating engine as specified 2026-10-05 … 2026-10-08, with follow-ups F-1 and F-4 | closed |
| **B5** | Block 5: the diagnostic result shows the current rating (LuisJRubioH/LevelUp-ELO#62) | closed |
| **B7** | Block 7: procedure resubmission and regrading — one current contribution per procedure | closed |
| **INV** | Single-use invitations: the teacher generates tokens per group; each enrols one student; unused ones expire; reusable group codes stop working | closed |
| **PM** | A procedure whose exercise is not in the bank records what was applied (0), not the computed delta (FR-024m, owner 2026-10-19) | closed |
| **TCH** | No enrolment without a teacher: the catalogue enrols only in a course the teacher of the student's group reviews, recorded with that group (FR-028v, FR-028w, owner 2026-10-21) | closed |
| **DXE** | Diagnostic evidence: a topic with fewer than two diagnostic questions is shown as «Pocos datos», not as a strength or a gap (FR-020d, assumption 2026-12-11 for owner review) | closed |
| **GA** | A teacher's group from another of their groups (class rehearsal, 2026-12-23): the teacher adds the students of one of their groups to another of their groups — the same class in a second subject — enrolled in its course with it, as an invitation enrols, without invitations | closed |

## Clarifications

### Session 2026-10-05 (during /speckit-specify)

- Q: What is the canonical rating key (D-1)? → A: one rating per topic; a course rating is the
  derived average of its topics, never stored (FR-029, FR-029a).
- Q: Which rank scale is shared by every surface? → A: the student API's 16 levels "Aspirante →
  Leyenda Suprema"; the diagnostic league stays a separate placement label (FR-031, FR-031a).
  *(Superseded for the result screen on 2026-10-13: it shows the current rank label, FR-031a.)*
- Q: Which topics receive a PvP delta? → A: every topic the player has rated in the match's
  course, shifted by the full delta, so the course average moves by exactly the delta (FR-029b).

### Session 2026-10-06 (/speckit-plan, data contradiction found)

- Q: Is a topic rating per topic name across courses, or per topic within one course? → A: per
  course and topic. Courses are separate contexts (e.g. "Álgebra Básica" is a course level, not a
  topic; "Geometría" in grade 6 and grade 7 are different courses a student is promoted through).
  Identity uses stable course and topic identifiers; labels may coincide (FR-029, FR-029a,
  FR-033 … FR-036 rewritten).
- Q: After promotion, do previous-grade courses count in the overall rating? → A: no — only
  enrolled courses of the current level and grade with rated topics, weighted equally; earlier
  courses kept as history; no ratings yet → "pending diagnostic"; a lower number after promotion
  is a new-context baseline, never shown as a loss (FR-028a, FR-028b, FR-028c).
- Q: How certain are migrated legacy values? → A: attempts/diagnostics only establish which
  contexts are eligible; migrated values are approximate baselines with recorded provenance,
  never described as exact recovery; a legacy row with no eligible context stays unassigned and
  the diagnostic initializes (FR-034, FR-034a, FR-034b).

### Session 2026-10-06 (/speckit-analyze remediation, owner + expert review)

- Q: What ranks a group? → A: precedence — an explicitly requested, validated and authorized
  course; otherwise the group's course; otherwise the overall rating. One basis per list, applied
  to every participant and shown in the response/UI; students without a rating on that basis are
  listed last as "pending diagnostic", never ranked on another rating (FR-028d, FR-028f).
- Q: How are ties and positions decided? → A: one explicit tie rule; a position is the index in
  the same ordered list the ranking returns (FR-028h). *(Superseded the same day — next bullet.)*
- Q: Do equal ratings share a rank? → A: yes — competition ranking (1, 2, 2, 4). Ratings are
  compared at the precision the UI displays them; attempt count is never a tie-breaker; user id
  only orders display within a tie and never changes the shared rank; pending-diagnostic students
  come last with no numeric rank (FR-028h, US6-AS8).
- Q: At what precision are ranking ratings compared and shown? → A: whole numbers
  (`RATING_DISPLAY_DECIMALS = 0`). Stored ratings, rating updates and intermediate averages keep
  full precision; only the final derived rating used for ranking comparison and display is rounded,
  by one backend rule (half up on the decimal value: 1199.5 → 1200, 1200.5 → 1201), and clients show
  the returned value without rounding it again (FR-028h, FR-028i).
- Q: Must a rating and its rank label agree when shown together outside rankings? → A: yes —
  wherever a current rating and its rank label appear together, both derive from the same
  backend-rounded display value (half up); full precision stays in storage and calculations
  (FR-028j; boundary 999.6 → "1000", "Plata I").
- Q: Where may rating arithmetic live? → A: calculations in the domain; orchestration in one
  application read service; participant selection and raw rows in repositories. Adding a
  domain-computed delta atomically in SQL is persistence, not arithmetic (plan, research R3).

### Session 2026-10-07 (/speckit-implement, Phase 2 pin review, owner decision)

- Q: Is an explicit response time of 0 s a missing value or an invalid one? → A: invalid. The
  attempt is recorded; the student's rating and uncertainty and the item's difficulty stay
  unchanged. Only an absent value is treated as 30 s (FR-008a). *(Found while pinning FR-008:
  today an explicit 0 is read as absent and moves the rating.)*
- Q: How precise must stored ratings be on PostgreSQL? → A: as precise as on SQLite — the rating
  and uncertainty columns of the new table are `DOUBLE PRECISION` on PostgreSQL (SQLite `REAL` is
  already 8 bytes), so a stored value displays the same number and rank label on both engines
  (FR-028i; 999.4999999 → 999 "Plata II" on both). *(PostgreSQL `REAL` stores it as 999.5, which
  displays 1000 "Plata I".)*
- Q: With a retry key, which values does an answer return, given that PostgreSQL stores attempt
  values in 4 bytes? → A: the persisted attempt values, on the first response and on every retry,
  so both are identical; the stored rating and every later calculation keep full precision and are
  never derived from the persisted attempt values (FR-012a). Widening the attempt columns was
  rejected: it is a type change (AGENTS R8). *(Found at the Phase 3 checkpoint: a first response of
  1243.66 and a retry of 1243.67.)*

### Session 2026-10-08 (follow-up F-1, owner decisions)

Found while surveying roadmap follow-up F-1 (`docs/sdd/f1-semillero-survey.md`): a semillero
student with a grade was offered no course, one without a grade was offered all 36, registration
accepted semillero without a grade and `/enroll` accepted any existing course.

- Q: Does a semillero student need a grade? → A: yes, a grade from 6 to 11 is mandatory; a
  registration without one is rejected, and the catalogue is exactly the six semillero courses of
  that grade (FR-028k, FR-028m).
- Q: Which courses may a student enrol in? → A: only the courses of their catalogue, on every
  level; any other enrolment request is rejected (FR-028m).
- Q: What do teacher invitations do? → A: they keep their purpose, explicit access to the group's
  course across levels, but a semillero student needs a grade to use one. An invitation never
  changes the student's level or grade, and the invited course does not become part of the
  catalogue, so it never counts toward the overall rating (FR-028l).
- Q: What about existing semillero students without a grade? → A: no grade is assigned
  automatically. Before the change ships they are counted and given their grade by the documented
  procedure (`docs/sdd/f1-semillero-survey.md` § 3); any account still without a grade has an
  empty catalogue, no current course and a "pending diagnostic" rating (FR-028k, FR-028b).
- Q: Who changes a student's grade later (promotion)? → A: out of this spec — spec 004
  (identity and access); FR-028c already defines what promotion does to ratings.
- Q: What does a semillero student without a grade see? → A: an empty catalogue with the notice
  «Necesitamos registrar tu grado para mostrar tus cursos. Contacta a tu docente o al
  administrador.» No grade is assigned automatically, and the courses they are already enrolled
  in — including any reached by a valid invitation — stay listed and open for practice (FR-028o).
- Q: Where does a course reached by invitation appear? → A: among the student's enrolments,
  marked as outside the catalogue; it is never offered in the catalogue to explore (FR-028l).
- Q: What if an old database's `courses.block` constraint does not accept one of the four
  blocks? → A: the migration stops with a clear error naming the missing values and changes
  nothing; the automatic widenings (PostgreSQL drop and re-add, SQLite table rebuild) are removed.
  Any manual repair is prepared and reviewed separately, with a backup; this decision does not
  authorise running that DDL (FR-028n, `docs/sdd/f1-semillero-survey.md` § 4.3).

### Session 2026-10-05 (/speckit-clarify)

- Q: What happens to ratings already stored under a course id or course name? → A: existing topic
  ratings are preserved; a missing topic rating is initialized only for topics the student
  actually practised, from the legacy course rating as an approximate baseline; legacy rows are
  kept but excluded from active reads and averages; the migration is idempotent; if both a
  course-id and a course-name row exist, a deterministic rule picks one and they are never added
  together; historical attempts are not replayed (FR-033 … FR-036).
- Q: Is the overall rating the mean of topic ratings or of course ratings? → A: mean of course
  ratings, each the mean of its existing topic ratings; unrated topics, courses with no rated
  topic and legacy rows excluded; recorded as [CHANGE] (FR-028a). *(Fallback refined on
  2026-10-06: "pending diagnostic" instead of 1000.)*
- Q: What does a PvP result do to a player with no rated topic in the course? → A: their ratings
  stay unchanged; an applied delta of 0 is persisted with reason `no_rated_topics` and reported;
  the opponent's delta applies normally; completion stays idempotent; matchmaking eligibility is
  a follow-up for spec 007 (FR-029c).

### Session 2026-10-08 (follow-up F-4, owner decisions)

Found while surveying follow-up F-1 (`docs/sdd/f1-semillero-survey.md` § 1): `next-question`,
`/answer` and the diagnostic endpoints worked on any course. A colegio student with no enrolment
was served a `probabilidad` (universidad) item and its answer stored a rating of 1018 there.

- Q: Which practice endpoints check enrolment? → A: all three doors — the next practice item, the
  practice answer and the diagnostic (its status and questions, and its submission) (FR-037,
  FR-037a).
- Q: What counts as enrolled? → A: any enrolment of the student in that course, from their
  level's courses or through a valid invitation code; an invitation course is practised like any
  other.
- Q: When is a request refused? → A: before any item is served and before any rating, attempt,
  item difficulty, retry record or diagnostic result is read for update or written; a refused
  request changes nothing (FR-037a).
- Q: How is it tested? → A: allowed and denied access, the denied side with no side effect
  (US8-AS1 … AS5).

### Session 2026-10-13 (block 5, owner decision)

Found while reviewing the diagnostic screen: its result shows «ELO INICIAL», the average of the
diagnostic's per-topic values, including topics the diagnostic did not set because they already
had practice (FR-021). Reproduced on `redesign @ 1d6fcf6`: a student whose topic rating was
1058.16 retook the diagnostic and saw 920 for the course and for that topic, while the stored
rating stayed 1058.16; the course page kept showing 920 afterwards.

- Q: What rating does the diagnostic result show? → A: one figure only, the student's current
  rating read through `RatingReadService`, with its `display_rating` and `rank_label` — right after
  the submission and whenever the result is shown again. The diagnostic's own estimate is never
  presented as the current rating, and no other rating figure appears next to it (FR-020a).
- Q: Which league does it show? → A: the rank label of that current rating; the separate
  placement league of the diagnostic is no longer shown (FR-031a, superseding its earlier text).
- Q: Is the per-topic breakdown kept? → A: yes, the diagnostic's own breakdown — strengths,
  intermediate, gaps — kept apart from the accumulated rating, with no rating figure per topic
  (FR-020b).
- Q: How does the result tell apart what the diagnostic did? → A: each topic is marked as
  initialized or kept, and the message follows the actual outcome: all initialized «Esta es tu
  valoración inicial»; all kept «Tu valoración se mantiene. Este diagnóstico te ayuda a identificar
  qué reforzar»; some of each «Conservamos tu valoración en los temas que ya practicaste y
  establecimos la inicial en los restantes» (FR-020c). The rule that protects practised topics
  (FR-021) is unchanged.

Delivered as one pull request holding the amendment, its implementation, its tests and its
§ Traceability rows, so no `PENDING` row of this spec reaches the base branch.

### Session 2026-10-13 (block 7, owner decisions — delivery B7)

Found while surveying procedure grading on `redesign @ 1d6fcf6` (both repositories): a student may
resubmit a procedure that was already graded; the row goes back to review with the previous grade
erased, and the next grade adds its **full** delta again — grade 80 (+6), resubmission, grade 30
(−4) leaves +2 instead of −4. `elo_delta` stores the computed delta, not the one the floor of 0 let
through (rating 3, grade 0: −3 applied, −10 stored). No history of grades is kept.

- Q: How many contributions does a procedure have? → A: one current contribution to the rating
  per procedure (FR-024b).
- Q: What does a resubmission do? → A: it returns the procedure to review and keeps, provisionally,
  the effect of the last teacher grade (FR-024c).
- Q: What does a regrade apply? → A: only the difference from that procedure's previous
  contribution (FR-024d), atomically and idempotently: retries and simultaneous validations never
  duplicate an effect (FR-024g). AI-proposed scores never move the rating (FR-024).
- Q: How is the floor of 0 handled? → A: it is respected; the correction is computed from the
  contribution actually applied, never from the computed delta (FR-024d, specified below). The
  computed and the applied amounts are kept apart (FR-024e, FR-024f).
- Q: What history is kept? → A: what explains each review and its adjustment (FR-024e).
- Q: What about procedures graded before? → A: no stored rating is changed automatically before it
  is checked that the available data identify the effect actually applied (FR-024h).
- Q: How is it proven? → A: on SQLite and PostgreSQL: equal, higher and lower regrade, pending
  resubmission, retries, concurrency and the floor (US9).

### Session 2026-10-14 (block 7, owner answers — delivery B7)

- B7-P1, B7-P2 and B7-P3: the recommendations are approved. A regrade comes with the new
  submission (B7-P3).
- B7-P4 is replaced by rules for a file that was already uploaded (compared by its SHA-256):
  - another student's file, in any exercise: the new upload is graded 0 automatically, marked as a
    copy and shown so to the teacher (FR-024i);
  - the student's own file from another exercise: refused, telling them it belongs to another
    exercise (FR-024j);
  - the same file again in the same exercise: refused, telling them it was already uploaded;
    nothing changes (FR-024k).
- The automatic 0 is a procedure signal that no teacher gives: the constitution's rule «Teacher
  authority» and its list of rating writers are amended for it (LuisJRubioH/LevelUp-ELO#71).
- Production may already hold two procedures for one student and item. A read-only count comes
  before FR-024a's constraint; any merge is prepared apart, with a backup.

### Session 2026-10-15 (owner answers, approved)

Found while reviewing groups: a group has one reusable invitation code (`groups.invite_code`,
Teacher → Grupos «Generar código»). Whoever holds it joins the group's course — FR-028l lets it open
a course outside the student's catalogue — so a code forwarded once lets anyone in, and the teacher
cannot tell who came in with what they sent.

- Q: May one invitation be used by more than one student? → A: no — «hagamos que sean tokens de
  único uso. Que cuando se lo mando a un estudiante si este lo usa no pueda usarlo nadie más». The
  first student who redeems an invitation consumes it; anyone else is refused (FR-028q, FR-028r).
- Q: Who generates them? → A: the teacher, for their own group, several at once, one per student;
  not the admin («los genera el docente») (FR-028p, FR-028t).
- Q: Does an unused invitation last forever? → A: no, it expires («vencen sin usarse»). The owner
  gave no period: 30 days, a server setting (`INVITATION_TTL_DAYS`), is the recommended default
  (FR-028p).
- Q: What happens to today's group codes? → A: they stop working when this ships («los actuales
  se van»). The column is kept (AGENTS R8) and no longer read (FR-028u).

Delivered as delivery INV in one pull request holding the amendment, its implementation, its tests
and its § Traceability rows.

### Session 2026-10-18 (block 7, owner answers after the review of LuisJRubioH/LevelUp-ELO#77)

Found while reviewing how production's data reaches block 7: on `main` a validated procedure's
delta is added to the rating only when the rating is read (the last answer's rating plus the sum of
the validated deltas); the stored rating (`student_topic_elo`) is the last answer's rating, and
the transfer carries that stored rating, not the procedures. A procedure's delta reaches the
transferred rating only through a later answer stored under the item's topic, and then once per
such answer. The stored delta therefore does not identify the effect actually in the rating,
whatever its sign.

- Q: Which procedures graded before block 7 have a known contribution? → A: none. Every procedure
  with a stored delta, validated or resubmitted and pending, gets an unknown contribution and
  keeps its rating unchanged until it is reviewed one by one (FR-024h). This replaces the part of
  B7-P1 that took a non-negative stored delta as the contribution. The read-only count before the
  switch also reports the procedures whose item's topic holds answers after their grading.
- Q: How does a copy's 0 differ from a teacher's 0? → A: only in its reason: it is the same
  grading, with the same correction, floor and contribution; where the contribution is unknown,
  neither moves the rating (FR-024i).
- Q: What does a teacher see when grading a review that a resubmission replaced? → A: a refusal
  saying the student resubmitted, nothing changes, and the queue reloads with the new submission
  (FR-024l).
- Q: May a refused upload leave its file behind? → A: no: a refused upload changes nothing,
  stored files included, and never removes a file a procedure uses (FR-024j, FR-024k).

### Session 2026-10-18 (survey 002 P1, owner decision)

Survey 002 (P1, `docs/sdd/persistence-survey.md` § 4.1) reproduced on PostgreSQL a rating delta
lost to a concurrent answer: the answer read 1000, a procedure committed +10, and the answer wrote
1005. Block 7 already made the procedure writer lock the student before it reads, as the answer
does; the finished PvP match still did not, and lost its delta the same way.

- Q: Where is it fixed? → A: as a spec 001 follow-up, test first, in its own pull request: it breaks
  the rule that every rating writer applies its effect exactly once (constitution II; FR-010,
  FR-024d, FR-029b). `finish_pvp_match` locks both students, in id order, before it writes; SQLite
  already serialised them.

### Session 2026-10-19 (survey 006 T10, owner decision)

Grading a procedure whose exercise is not in the bank recorded the grade with 0 applied
(FR-024f) but marked the procedure `elo_applied = 1` with the computed delta. Uploads accept free
exercise ids (such as `taller_3_p5`), which the bank never had, so at grading time an exercise
removed from the bank and a free id look the same.

- Q: What does a teacher's grade do then? → A: it is graded as today — every procedure stays
  gradable, workshop ids included — and applies nothing; the procedure records what was applied,
  0, and is not marked as applied. Refusing such grades with 409 was considered and rejected: no
  free-id procedure could be graded (owner, 2026-10-19).

### Session 2026-10-21 (owner decision, before the production switch — delivery TCH)

A course taken from the catalogue is enrolled with no group (delivery INV: the catalogue joins no
group). Spec 006 FR-050 shows a procedure to the teacher whose group links the student to the
item's course, so a procedure in such a course reaches the teacher of the student's group only when
that group has no course; otherwise it reaches no teacher. On `main` the teacher of a student's
group sees every procedure of that student, so the redesign would open this gap at the switch.

- Q: Who reviews the procedures of a course taken from the catalogue? → A: no student enrols in a
  course without a teacher. The catalogue enrols only in a course the teacher of the student's
  group reviews — a group with no course, or the group's own course — and the enrolment is
  recorded with that group; any other course is reached through a teacher's invitation (FR-028v,
  FR-028w; owner, 2026-10-21).
- Q: What happens to the enrolments without a teacher that already exist? → A: nothing: they are
  kept as they are. Production holds only demo accounts, so no repair is needed (owner,
  2026-10-21).
- Q: Before or after the production switch? → A: before, because the gap comes with the redesign
  (owner, 2026-10-21).

### Session 2026-12-11 (QA finding, assumption for owner review — delivery DXE)

Found in the app test of 2026-12-11 (Álgebra Semillero 6.°): 6 of the 7 topics of the diagnostic
came out «BRECHA» on a single wrong answer (0/1). The diagnostic has 10 questions spread over the
course's topics, so most topics get one or two. One answer says little about a topic, and a red
«Brecha» on it discourages a student who is starting.

- Q: When is a topic rated in the diagnostic result? → A (assumption, owner to review): from two
  questions of that topic on. With fewer, the topic is shown as «Pocos datos» («insufficient»),
  neither strength nor gap, in a neutral colour, with a note that practice will measure it
  (FR-020d). The same applies to 1/1: one right answer is not a strength either.
- Q: Does the diagnostic ask more questions to reach two per topic? → A: no. Some Semillero 6.°–9.°
  courses hold only 4–7 questions, and the diagnostic already takes all of them; asking more would
  empty the bank before practice. The diagnostic's length and selection are unchanged.
- Q: Does a one-question topic still get a starting rating? → A: yes, FR-020 is unchanged: one
  answer moves it by at most 34 from 1000, which practice corrects quickly. Only the label changes.
- Q: What about results stored before? → A: the label is read again from each topic's correct and
  total answers whenever the result is shown, so an old 0/1 «Brecha» is shown as «Pocos datos».

### Session 2026-12-23 (class rehearsal — delivery GA)

- The team's teacher will use Oulad in class from 2027-01-18 with the same class in two subjects
  (Trigonometría, Precálculo y cálculo). A rehearsal on a local copy found the two ways into a
  second group: the admin's import (spec 009) moves the student's main group to the new one, so
  the class would leave the first subject's group; single-use invitations (FR-028p) need one code
  per student, copied one by one. She approved adding a third way (2026-12-23: «Aprobar la lista»).
- The teacher picks one of their own groups as the source and one of their groups with a course as
  the target; every student the source lists (main group or enrolment through it, as the teacher
  console lists them, spec 006) is enrolled as a redeemed invitation enrols (`_enrol`), so they stay in the first group
  through its enrolment. A semillero student without a grade is skipped, as an invitation refuses
  them; a student already enrolled with the target is counted, not changed.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A practice answer updates my rating correctly (Priority: P1)

A student answers a practice item. Their rating for that course moves up when they answer
correctly and down when they answer incorrectly, by an amount that depends on how surprising the
result was and how settled their rating already is. The item's difficulty moves the opposite way.

**Why this priority**: this is the core loop of the product; every other feature reads its result.

**Independent Test**: submit answers for one student on one item and compare the stored rating,
uncertainty and item difficulty with the formulas in FR-001…FR-006.

**Acceptance Scenarios**:

1. **US1-AS1** — **Given** a student with no rating for the item's topic, **When** they answer an item
   of difficulty 1000 correctly in 20 s, **Then** their rating becomes 1016.00 (1000 + 32 × 1 ×
   (1 − 0.5)), their uncertainty becomes 332.5, and the item's difficulty becomes 984.
   *(Since delivery UK the item's change follows its uncertainty, FR-005a: 968 for an item no real
   student has answered, U = 350.)*
2. **US1-AS2** — **Given** the same starting point, **When** they answer incorrectly in 20 s,
   **Then** their rating becomes 984.00 and the item's difficulty becomes 1016. *(Since delivery
   UK: 1032 for an item no real student has answered, FR-005a.)*
3. **US1-AS3** — **Given** a student, **When** they answer in 2 s (or 601 s), **Then** the
   attempt is recorded and neither their rating, their uncertainty nor the item's difficulty
   changes.
4. **US1-AS4** — **Given** an answer already accepted with a retry key, **When** the same request
   is sent again with the same key, **Then** the original result is returned and nothing changes
   a second time.
5. **US1-AS5** — **Given** a retry key already used for a different answer, **When** it is
   reused, **Then** the request is rejected as a conflict.
6. **US1-AS6** — **Given** eight answers from the same student arriving at the same moment,
   **When** all complete, **Then** the final rating equals applying them one after another
   (no update is lost).
7. **US1-AS7** — **Given** a client that submits an answer for an item with a difficulty, topic
   or option set of its own, **When** the answer is processed, **Then** the stored item data is
   used and an option that does not belong to the item is rejected.

---

### User Story 2 - The next item fits my level (Priority: P1)

A student asks for the next practice item. They get one they have a reasonable chance of
answering — not trivial, not hopeless — preferring items they have not seen yet.

**Why this priority**: adaptive selection is the product's promise; it consumes US1's rating.

**Independent Test**: with a fixed item pool and a fixed random seed, request items for a given
rating and history and check which items are eligible and which one is chosen.

**Acceptance Scenarios**:

1. **US2-AS1** — **Given** a rating of 1000 and items of difficulty 600, 950, 1100 and 1600,
   **When** the next item is requested, **Then** it is 950: 600 and 1600 are more than 250 away,
   and 1100 gives a success chance of 0.36, outside the 0.40–0.75 band (950 gives 0.57).
2. **US2-AS2** — **Given** no item inside the 40–75 % band, **When** the next item is requested,
   **Then** the band widens by 5 points on each side, up to 10 times, and then falls back to the
   whole pool.
3. **US2-AS3** — **Given** unseen items exist, **When** the next item is requested, **Then** it is
   unseen; only when none remain does an item failed this session at least 3 questions ago become
   eligible, and only then a previously answered one.
4. **US2-AS4** — **Given** an item answered correctly in this session, **When** the next item is
   requested, **Then** it is never offered again in this session.
5. **US2-AS5** — **Given** every eligible item is exhausted and the rating is at least 1800,
   **When** the next item is requested, **Then** the student is told they have reached mastery.

---

### User Story 3 - The diagnostic sets my starting point (Priority: P2)

A student takes the course diagnostic. Their starting rating per topic reflects how they did,
without ever erasing progress they already made in practice.

**Why this priority**: it removes the cold start, but only once per course.

**Independent Test**: submit a diagnostic with known answers and check the starting ratings.

**Acceptance Scenarios**:

1. **US3-AS1** — **Given** no practice yet, **When** the student answers a diagnostic item of
   difficulty 1200 correctly, **Then** that topic's starting rating rises by 22 from 1000 (14
   below difficulty 1100, 34 at 1450 or above; wrong answers −20 / −12 / −6 respectively).
2. **US3-AS2** — **Given** a very poor diagnostic, **When** it is scored, **Then** no starting
   rating is set below 760.
3. **US3-AS3** — **Given** the student already practised a topic, **When** they retake the
   diagnostic, **Then** that topic's rating is not overwritten.
4. **US3-AS4** — **Given** a skipped question ("I don't know"), **When** it is scored, **Then** it
   does not change the rating.

5. **US3-AS5** — **Given** no practice yet, **When** the student submits the diagnostic, **Then** the
   result shows the current course rating as its only figure, with its rank label, every
   diagnosed topic marked as initialized, and «Esta es tu valoración inicial».
6. **US3-AS6** — **Given** one topic with practice (rating 1058.16) and one without, **When** the
   student retakes the diagnostic and fails the practised topic's questions, **Then** that topic
   is marked kept and its rating stays 1058.16, the other is marked initialized, the figure shown
   is the current course rating (not the diagnostic's values), and the message is «Conservamos tu
   valoración en los temas que ya practicaste y establecimos la inicial en los restantes».
7. **US3-AS7** — **Given** a diagnostic taken earlier and practice since, **When** the student returns
   to the course, **Then** the figure is the current course rating, with that diagnostic's
   breakdown, marks and message unchanged.
8. **US3-AS8** — **Given** practice in every diagnosed topic, **When** the student retakes the
   diagnostic, **Then** every topic is marked kept, no rating changes, and the message is «Tu
   valoración se mantiene. Este diagnóstico te ayuda a identificar qué reforzar».
9. **US3-AS9** — **Given** a diagnostic with one question of a topic, **When** the student answers it
   wrong (or right), **Then** the topic is shown as «Pocos datos», not as a gap (or a strength), and
   its starting rating is still set by FR-020.
10. **US3-AS10** — **Given** two or more questions of a topic, **When** the result is shown, **Then**
   the topic is a strength, intermediate or gap by its share of right answers (FR-020b).

---

### User Story 4 - A teacher's grade on my procedure adjusts my rating once (Priority: P2)

A teacher grades a handwritten procedure. The student's rating moves by a small amount tied to the
grade, exactly once. An AI-proposed grade never moves it.

**Why this priority**: it rewards reasoning, not just the final answer, and it is the teacher's
authority (constitution, Domain Rules).

**Independent Test**: validate one submission, then try to validate it again; compare ratings.

**Acceptance Scenarios**:

1. **US4-AS1** — **Given** a pending submission, **When** the teacher grades it 80/100, **Then**
   the student's rating rises by 6 ((80 − 50) × 0.2).
2. **US4-AS2** — **Given** an already graded submission, **When** a second validation is
   attempted, **Then** the rating does not change again.
3. **US4-AS3** — **Given** an AI-proposed score on a submission, **When** it is stored, **Then**
   the rating does not change.
4. **US4-AS4** — **Given** a teacher who does not own the student's group, **When** they try to
   validate, **Then** nothing changes.
5. **US4-AS5** — **Given** a grade outside 0–100, **When** it is submitted, **Then** it is
   rejected.

---

### User Story 5 - A finished PvP match adjusts my rating once (Priority: P3)

Two students finish a match. The winner gains and the loser loses rating (or both move toward
each other on a draw), exactly once, and the change persists.

**Why this priority**: secondary mode; the lobby itself belongs to spec 007.

**Independent Test**: finish a match twice (timer and last answer at once); compare ratings.

**Acceptance Scenarios**:

1. **US5-AS1** — **Given** two players with equal ratings, **When** one wins, **Then** the winner
   gains 12 and the loser loses 12 (K = 24).
2. **US5-AS2** — **Given** a match that is closed twice, **When** both closes complete, **Then**
   the change is applied once.
3. **US5-AS3** — **Given** a match left active by a restart, **When** it is expired, **Then** it is
   marked abandoned and no rating changes.
4. **US5-AS4** — **Given** a finished match, **When** the player answers their next practice item,
   **Then** the match's change is still reflected in their rating.
5. **US5-AS5** — **Given** a player with no rated topic in the match's course, **When** the match
   finishes, **Then** their ratings are unchanged, the match records and reports an applied change
   of 0 with reason `no_rated_topics`, and the opponent's change is applied.

---

### User Story 6 - My rating reads the same everywhere (Priority: P3)

A student or teacher looks at a rating, a predicted change, or a rank. The same underlying rating
gives the same number and the same rank on every screen.

**Why this priority**: trust; this is where the current drift is (D-1, D-2, rank tables).

**Independent Test**: for one student, compare the rating, preview and rank on every surface that
shows them.

**Acceptance Scenarios**:

1. **US6-AS1** — **Given** a student of the current level and grade with topic ratings 1100 and
   1300 in course X and 1000 in course Y, **When** their overall rating is shown, **Then** it is
   1100 — the mean of course X (1200) and course Y (1000), not the mean of the three topics
   (1133.33).
2. **US6-AS2** — **Given** a student about to answer, **When** the predicted gain/loss is shown,
   **Then** it equals the change the engine applies for that answer at that moment.
3. **US6-AS3** — **Given** one rating, **When** its rank is shown on any surface, **Then** it is
   the same rank.
4. **US6-AS4** — **Given** an exam submission, **When** it is graded, **Then** no rating changes.
5. **US6-AS5** — **Given** a student just promoted to a grade whose courses have no rated topic,
   **When** their overall rating is shown, **Then** it reads "pending diagnostic", not a number,
   and no negative change is shown.
6. **US6-AS6** — **Given** a promoted student whose new-grade diagnostic gives an overall rating
   lower than before, **When** it is shown, **Then** no loss or negative delta is shown, and the
   previous grade's course ratings remain viewable unchanged.
7. **US6-AS7** — **Given** a group tied to course C whose members are A (C rating 1200),
   B (C rating 1100, overall 1500) and D (no rating in C), **When** the group ranking is shown
   without a requested course, **Then** the basis shown is "course C (group)", the order is A, B,
   then D marked "pending diagnostic", and B is not ranked by its overall rating.
8. **US6-AS8** — **Given** ratings on the ranking's basis that are, after rounding to the display
   precision, 1250, 1200, 1200 and 1150, plus one pending student, **When** the ranking and each
   student's own rank are shown, **Then** the ranks are 1, 2, 2, 4; the two tied students appear in
   user-id order with the same rank; attempt counts do not affect the order; the pending student is
   last with no numeric rank; and each student's own rank equals the rank on their list entry.
9. **US6-AS9** — **Given** a student whose full-precision overall rating is 999.6, **When** it is
   shown on the student stats screen, the teacher dashboard, the teacher student report and a
   ranking, **Then** every surface shows 1000 with "Plata I"; for 999.4 every surface shows 999
   with "Plata II"; the stored rating stays 999.6 / 999.4.

---

### User Story 7 - My catalogue matches my level and grade (Priority: P2)

A student sees, and can enrol in, the courses of their education level — for semillero, of their
grade — and those are the courses whose ratings make up their overall rating. A teacher's
invitation can open a course of another level without changing either.

**Why this priority**: today a semillero student with a grade is offered no course at all, and the
courses offered and the courses counted in the overall rating come from two different rules.

**Independent Test**: register students of each level (semillero with each grade), list their
catalogue, try to enrol inside and outside it, join a group of another level by invitation, and
compare the overall rating before and after.

**Acceptance Scenarios**:

1. **US7-AS1** — **Given** a semillero student of grade 7, **When** their catalogue is shown,
   **Then** it is exactly the six grade-7 semillero courses, and those are the courses that count
   as current for their overall rating.
2. **US7-AS2** — **Given** a registration as a semillero student without a grade, or with a grade
   outside 6–11, **When** it is submitted, **Then** it is rejected and no account is created.
3. **US7-AS3** — **Given** a colegio student and a grade-6 semillero student, **When** they ask to
   enrol in a universidad course and in a grade-7 semillero course respectively, **Then** both
   requests are rejected and nothing is enrolled; a course of their own catalogue enrols normally.
4. **US7-AS4** — **Given** a grade-6 semillero student with an overall rating, **When** they join,
   through one of its invitations, a group whose course is a colegio course, **Then** they are
   enrolled in it and can practise it; their level and grade stay the same; the course is not in
   their catalogue; and their overall rating is still computed from their grade-6 courses only.
5. **US7-AS5** — **Given** a semillero student without a grade (an account created before this
   rule), **When** their catalogue and overall rating are shown, **Then** the catalogue is empty
   and the screen shows «Necesitamos registrar tu grado para mostrar tus cursos. Contacta a tu
   docente o al administrador.», the rating reads "pending diagnostic", a new invitation is refused,
   and left unused, until a grade is set, and the courses they are already enrolled in stay listed
   and open for practice.
6. **US7-AS6** — **Given** a colegio student enrolled by invitation in a universidad course,
   **When** their courses are listed, **Then** the course appears among their enrolments marked
   as outside the catalogue, is not offered in the catalogue to explore, and opens for practice.

---

### User Story 8 - I practise only the courses I am enrolled in (Priority: P1)

A student gets practice items, answers them and takes a course's diagnostic only in the courses
they are enrolled in — through their catalogue or through a teacher's invitation. Any other
course is refused before anything is served or stored.

**Why this priority**: today any signed-in student can be served items, answer them and set a
diagnostic baseline in any course, so ratings appear in courses the student never joined and
change what teachers and rankings read.

**Independent Test**: with one student enrolled through the catalogue, one through an invitation
and one not enrolled, request the next item, answer one, open and submit the diagnostic of the
same course; compare attempts, ratings, item difficulty and diagnostics before and after.

**Acceptance Scenarios**:

1. **US8-AS1** — **Given** a colegio student not enrolled in `probabilidad`, **When** they ask for
   its next practice item, **Then** the request is refused as forbidden and no item is served.
2. **US8-AS2** — **Given** that student and an item of `probabilidad`, **When** they submit an
   answer to it, with or without a retry key, **Then** it is refused as forbidden and no attempt,
   rating, item difficulty or retry record changes.
3. **US8-AS3** — **Given** that student, **When** they open `probabilidad`'s diagnostic or submit
   one, **Then** both are refused as forbidden: no question is served and no baseline or
   diagnostic result is stored.
4. **US8-AS4** — **Given** a student enrolled in a course of their catalogue and another enrolled
   through an invitation in a course outside their level, **When** each asks for that course's
   next item, answers it and takes its diagnostic, **Then** all of it works as today for both.
5. **US8-AS5** — **Given** a student who practised a course and then left it, **When** they ask
   for its next item or answer one of its items, **Then** it is refused as forbidden and their
   stored ratings in that course stay unchanged.

---

### User Story 9 - A regraded procedure counts once (Priority: P2) — delivery B7

A student resubmits a procedure and the teacher grades it again. The procedure's effect on the
rating is always that of its latest grade, as far as the floor of 0 allows — never the sum of every
grade it received.

**Why this priority**: today every regrade adds its full delta, so a procedure graded twice moves the
rating twice; the teacher's latest judgement must be the one that counts (constitution, Domain
Rules: teacher authority).

**Independent Test**: grade, resubmit and regrade one procedure on both engines; compare the rating
with the latest grade's delta.

**Acceptance Scenarios**:

1. **US9-AS1** — **Given** a procedure graded 80 (+6), **When** the student resubmits it and the
   teacher grades it 80 again, **Then** the rating does not move and the contribution stays +6.
2. **US9-AS2** — **Given** a procedure graded 60 (+2), **When** it is resubmitted and graded 90 (+8),
   **Then** the rating rises by 6 and the contribution is +8.
3. **US9-AS3** — **Given** a procedure graded 80 (+6), **When** it is resubmitted and graded 30 (−4),
   **Then** the rating falls by 10 and the contribution is −4.
4. **US9-AS4** — **Given** a procedure graded 80 (+6), **When** the student resubmits it, **Then** it
   is pending review and the rating keeps the +6 until the next grade.
5. **US9-AS5** — **Given** a grading request already applied, **When** it is retried, **Then** nothing
   changes again and the same result is returned.
6. **US9-AS6** — **Given** a resubmitted procedure, **When** two validations arrive at the same time,
   **Then** exactly one applies its correction.
7. **US9-AS7** — **Given** a rating of 3 and a procedure graded 0 (computed −10, applied −3), **When**
   it is resubmitted and graded 80 (+6) with the rating still 0, **Then** the correction is +9
   (6 − (−3)), the rating becomes 9 and the contribution is +6.
8. **US9-AS8** — **Given** two gradings of one procedure, **When** its history is read, **Then** each
   shows the grade, the computed delta, the correction asked, the amount applied, the teacher and
   the time.
9. **US9-AS9** — **Given** a graded procedure, **When** the student or the teacher sees its result,
   **Then** the rating effect shown is the amount applied, not the computed delta.
10. **US9-AS10** — **Given** a file another student already uploaded, for any item, **When** a
    student uploads it, **Then** the procedure is graded 0 and marked as a copy, the rating of the
    item's topic falls by 10 (floor 0), and the teacher sees it marked.
11. **US9-AS11** — **Given** a file the student already uploaded for another item, **When** they
    upload it for this one, **Then** it is refused with a message that it belongs to another
    exercise, and nothing changes.
12. **US9-AS12** — **Given** a file the student already uploaded for this item, **When** they upload
    it again, **Then** it is refused with a message that it was already uploaded, and nothing
    changes.
13. **US9-AS13** — **Given** a procedure graded before block 7 (contribution unknown), **When** the
    student uploads another student's file for it, **Then** it is graded 0 and marked as a copy,
    and the rating does not move — as a teacher's 0 would not.
14. **US9-AS14** — **Given** a procedure the student resubmitted while the teacher had its earlier
    submission open, **When** the teacher grades the earlier one, **Then** the grade is refused with
    a message that the student resubmitted, nothing changes, and the queue shows the new
    submission.
15. **US9-AS15** — **Given** a pending procedure whose exercise is not in the bank (removed after
    the upload, or a free exercise id), **When** the teacher grades it, **Then** the grade is
    recorded, no rating changes, and the procedure records 0 as its effect, not marked as applied.

---

### User Story 10 - An invitation opens the group for one student only (Priority: P1) — delivery INV

A teacher generates invitations for their own group, one per student, and gives each student their
own. The first student who uses an invitation joins the group's course; nobody can use it
afterwards. An invitation nobody uses expires, and the teacher can revoke one before it is used.

**Why this priority**: today a group has one reusable code. Anyone who gets it — forwarded by a
classmate, or kept from another year — joins the group, appears on the teacher's dashboard and in
the group's ranking, and can open a course outside their catalogue (FR-028l). The teacher must know
that whoever joined came in with what they sent (owner decision 2026-10-15).

**Independent Test**: on both engines, a teacher generates invitations; students redeem them once,
twice, after expiry, after revocation, at the same moment and when they cannot join; the old group
code is tried; another teacher, an admin and a student try to manage them.

**Acceptance Scenarios**:

1. **US10-AS1** — **Given** a teacher's group with a course, **When** the teacher generates 3
   invitations, **Then** they get three different tokens shown as `XXXXX-XXXXX`, each listed as
   unused and expiring 30 days after its creation.
2. **US10-AS2** — **Given** an unused invitation, **When** a student redeems it, typed with or
   without the hyphen and in any letter case, **Then** they are enrolled in the group's course with
   the group as FR-028l says, and the teacher sees the invitation used by the student's public name.
3. **US10-AS3** — **Given** an invitation one student already used, **When** a second student
   redeems it, **Then** it is refused with «Este código ya fue usado. Pide uno nuevo a tu docente.»
   and the second student is not enrolled.
4. **US10-AS4** — **Given** an invitation past its expiry, **When** a student redeems it, **Then** it
   is refused with «Este código venció. Pide uno nuevo a tu docente.», nothing is enrolled and the
   teacher sees it expired.
5. **US10-AS5** — **Given** an invitation the teacher revoked, **When** a student redeems it,
   **Then** it is refused as invalid and nothing is enrolled.
6. **US10-AS6** — **Given** a group's reusable code from the old system, **When** a student redeems
   it, **Then** it is refused as invalid and nothing is enrolled.
7. **US10-AS7** — **Given** one unused invitation, **When** two students redeem it at the same
   moment, **Then** exactly one is enrolled, the invitation is used by that one, and the other is
   told it was used.
8. **US10-AS8** — **Given** a semillero student without a grade, **When** they redeem an unused
   invitation, **Then** they are refused and the invitation stays unused for another student.
9. **US10-AS9** — **Given** a student already enrolled in the group's course with the group,
   **When** they redeem another invitation of that group, **Then** they are refused with «Ya estás en
   este grupo.» and that invitation stays unused.
10. **US10-AS10** — **Given** a teacher's group and its invitations, **When** another teacher, an
    admin or a student tries to generate, list or revoke them, **Then** it is refused — "not found"
    for a teacher, so the group is not revealed — and nothing changes. *(Amended by
    spec 006 FR-042: an admin, like a student, gets 403 on every teacher route, which reveals
    nothing about the group either.)*

### User Story 11 - Every course I enrol in has a teacher (Priority: P1) — delivery TCH

A student enrols from their catalogue only in a course their group's teacher reviews, so a
procedure they upload in it always reaches that teacher. For any other course they ask their
teacher for an invitation.

**Why this priority**: a course taken from the catalogue today has no teacher when the student's
group has its own course: the procedures uploaded in it reach nobody (spec 006 FR-050), so their
rating effect never comes. The owner decided on 2026-10-21 that no student enrols in a course
without a teacher, before the production switch.

**Independent Test**: on both engines, students with a group without a course, a group with a
course, no group, and a group whose teacher is deactivated or not approved enrol from their
catalogue; the courses list and screen are read; a procedure in the enrolled course is looked for
in the teacher's queue.

**Acceptance Scenarios**:

1. **US11-AS1** — **Given** a student whose group has no course and an approved, active teacher,
   **When** they enrol in a course of their catalogue, **Then** they are enrolled with that group,
   stay in the same group, and a procedure they upload in that course is in that teacher's queue.
2. **US11-AS2** — **Given** a student with no group, or whose group has another course, or whose
   group's teacher is deactivated or not approved, **When** they ask to enrol in a course of their
   catalogue, **Then** they are refused with «Pide a tu docente una invitación para este curso.»
   and nothing is enrolled; a student whose group has that course as its own, with an approved,
   active teacher, is enrolled with the group.
3. **US11-AS3** — **Given** the courses screen, **When** it lists a catalogue course the student
   is not enrolled in, **Then** it offers «Matricularme» only where the student's group's teacher
   reviews that course, and for any other says «Con invitación de tu docente» and leads to the
   invitation tab.

---

### User Story 12 - My class joins my second subject's group at once (Priority: P1) — delivery GA

**Why this priority**: a teacher with the same 35 students in two subjects otherwise hands out 35
codes, or has the admin move the class out of the first group.

**Independent Test**: on both engines, a teacher with two groups adds the first group's students
to the second; another teacher's group is refused.

**Acceptance Scenarios**:

1. **US12-AS1** — **Given** a teacher's group with students and another of their groups with a
   course, **When** the teacher adds the first group's students to the second, **Then** each is
   enrolled in the second group's course with it and stays in the first; doing it again changes
   nothing and says they are already members.
2. **US12-AS2** — **Given** a group of another teacher as source or target, or a target without a
   course, **When** the teacher asks, **Then** the answer is 404 and no one is enrolled.

### Edge Cases

- Response time exactly 3 s or exactly 600 s → valid (inclusive bounds).
- A diagnostic result stored before FR-020d with «gap» on 0/1 → shown as «Pocos datos»; a stored
  0/2 stays a gap (FR-020d).
- Missing response time → treated as 30 s (valid).
- An explicit response time of 0 s → invalid: recorded, nothing moves; not treated as missing
  (FR-008a).
- Uncertainty already at the floor (30) → stays at 30; changes are 32 × 30/350 ≈ 2.7 × surprise.
- A teacher grade of 50 → zero change, but the submission is still marked as applied.
- Procedure change on a topic with no rating → starts from 1000 and never goes below 0.
- A regrade whose correction would take the rating below 0 → the floor applies again; the amount
  applied is recorded and the contribution is the previous one plus that amount (FR-024d).
- The same grade again after a penalty the floor limited (rating 3, grade 0: −3 applied) → the
  correction is −7 (−10 − (−3)) if the rating allows it now: a same-grade regrade applies that
  remainder (B7-P2).
- Two first submissions of one procedure at the same time → one procedure (FR-024a).
- Course with no rated topics → selection and PvP expectation use 1000; every display shows
  "pending diagnostic" (FR-029a).
- Requested ranking course that does not exist → rejected; one the requester may not see →
  refused (FR-028d).
- A list limit that cuts through a tie → the shown entries keep their shared rank; ranks are never
  recomputed for the shortened list (FR-028h).
- Two ratings that differ only below the display precision → they tie (FR-028h).
- A rating just below a rank threshold that displays at the threshold (999.6 → 1000) → the label
  is the threshold's ("Plata I"), matching the number shown (FR-028j).
- A stored rating of 999.4999999 → 999 with "Plata II" on both databases; storage never turns it
  into 999.5 (FR-028i).
- A rating of exactly n.5 → rounds up to n + 1 for display and ranking (FR-028i); intermediate averages are
  never rounded, so topics 1200.4, 1200.4, 1201.4 give a course ranking value of 1201, not 1200.
- Legacy row with no eligible context → kept unassigned and excluded; the diagnostic initializes.
- Promotion → the overall rating switches to the new grade's courses; until one has a rated topic
  it reads "pending diagnostic".
- Two items with the same difficulty → the chosen one is kept by identity, not by difficulty.
- Practice filtered to a topic that has no items → falls back to the whole course pool.
- Practice, an answer or a diagnostic for a course that does not exist → refused like a course the
  student is not enrolled in (FR-037).
- A retry of an accepted answer after the student left the course → refused like any answer; the
  stored attempt stays as it was (FR-037a).
- A retry key longer than 128 characters or empty → rejected.
- A diagnostic containing the same item twice, or an item from another course → rejected.
- An invitation to a course that is already in the student's catalogue → an ordinary enrolment:
  the course counts as current (FR-028l only covers courses outside the catalogue).
- A semillero course of another grade reached by invitation → accessible, never current; the
  student's grade does not change (FR-028l).
- A semillero account without a grade → empty catalogue, the notice of FR-028o and "pending
  diagnostic" until its grade is set; no grade is inferred from its enrolments (FR-028k). Its
  existing enrolments are not removed: they stay listed and open for practice, and none counts as
  current.
- A database whose block constraint lacks one of the four blocks → the migration stops before
  changing anything, naming the missing values (FR-028n); one that accepts the four plus extra
  values → no DDL, the extra values stay.
- A diagnostic result stored before block 5 → it never recorded which topics it set; the
  figure is the current rating, and its topics carry no initialized/kept mark and no outcome
  message (FR-020c).
- An invitation typed in lower case, with spaces or without its hyphen → the same invitation
  (FR-028q).
- A semillero student without a grade who types an unknown or used invitation → refused for the
  grade: the grade is checked before the invitation is read (FR-028s).
- A student enrolled in the group's course from their catalogue, without the group → the invitation
  is redeemed and the enrolment takes the group (FR-028q).
- One student redeems two invitations of the same group at the same moment → one enrols them; the
  other is refused as already a member and stays unused (FR-028s).
- An invitation of a group whose teacher is deactivated or no longer approved → refused as invalid
  (FR-028r); that teacher no longer manages its invitations (FR-028t).
- An invitation used, or revoked, before its expiry → it stays used, or revoked, after the date
  passes (FR-028t).

- A catalogue enrolment request that names a group → the group is ignored; the student is
  enrolled with their own group or refused (FR-028v), and never joins another group.
- A student already enrolled in the course, through an invitation or before this rule → the request
  changes nothing: the enrolment keeps its group (FR-028v).
- A student who later moves to another group keeps the enrolment with the old group, so the old
  group's teacher keeps that course's procedures (spec 006 N7).
- A student who left their group's course enrols in it again from the catalogue, while it is in
  their catalogue (FR-028v); a course reached only by invitation needs a new invitation.
- A student who registered publicly has no group → every catalogue course says «Con invitación de
  tu docente»; they enrol only through an invitation (FR-028v, FR-028w).
- Enrolments without a group made before this rule → kept as they are (owner, 2026-10-21:
  production holds only demo accounts).

## Requirements *(mandatory)*

### Functional Requirements

Delivery UK — the calibration safety net before class:

- **FR-005a** [CHANGE]: When a valid practice answer from an account that is not a test account is
  processed, the system shall change the item's difficulty by
  `32 × (1 + U / 350) × ((1 − result) − (1 − P))`, where U is the item's uncertainty, instead of
  FR-005's `32 × …`, so that an item no real student has answered yet (U = 350) moves twice as fast
  as the student. *(Bank difficulties were set by hand; in the semillero trial items shown as easy
  were too hard.)*
- **FR-006a** [CHANGE]: When a valid practice answer from an account that is not a test account is
  processed, the system shall reduce the item's uncertainty to `max(30, U × 0.95)`, instead of
  keeping it unchanged (FR-006).
- **FR-008b** [CHANGE]: If a practice answer comes from a test account, then the system shall move
  the account's own rating and uncertainty as usual and leave the item's difficulty and uncertainty
  unchanged; the recalibration script's rows (spec 008 FR-032) shall leave test accounts' attempts
  out.
- **FR-017a** [CHANGE]: While the selection's uncertainty — the mean RD of the topics the selection
  rating comes from, 350 when none is rated — is above 210 (about the first ten valid answers from
  350), the system shall use the band 0.60–0.85 instead of FR-017's 0.40–0.75, widening it the same
  way.

Delivery UD — the groups screen before class:

- **FR-051** [CHANGE]: A group's invitations shall offer to copy every unused code at once, one
  per line («Copiar los N sin usar»), and «Anular» shall ask first («¿Anular el código …?») and
  revoke the code only on yes.
- **FR-052** [CHANGE]: The teacher's groups screen shall name each group's course by its name,
  not its code, and open a group as soon as it is created.

Delivery UG — the courses and feedback screens before class:

- **FR-053** [CHANGE]: The courses screen shall name the course an access code opened by its name
  when it knows it, and, while an enrolment or a leave is sent, only the button pressed shall wait.
- **FR-054** [CHANGE]: When the feedback screen cannot load the student's procedures, its message
  shall carry a «Reintentar» button that asks again.

Delivery UL — what the public page says before class:

- **FR-055** [CHANGE]: The public page and the sign-in screen shall give the bank's question count
  as of 2026-12-26 without the public contests («+8.100 preguntas»: 8.620 active, 454 of them DIAN
  and SENA), and shall not call the questions «calibradas» while calibration waits for real use.
- **FR-056** [CHANGE]: The public page shall not name the public contests (DIAN, SENA), and signing
  up shall not offer «Concursos» as a level, until the team brings them back.

Delivery UA — contrast and accessibility of the public page:

- **FR-057** [CHANGE]: On the public page, secondary text (`--mute`) shall reach a contrast of at
  least 4.5:1 on every surface of both themes, and in the light theme the turquoise accent shall
  too, with the focus ring at least 3:1.
- **FR-058** [CHANGE]: No text of the public page shall be smaller than 10 px (the pixel labels were
  7 to 9 px).
- **FR-059** [CHANGE]: When the visitor asks for less motion, the public page's floating chips,
  scrolling strip and chat bubbles shall not move.
- **FR-060** [CHANGE]: The public page's language switch shall say which language is chosen
  (`aria-pressed`).

Delivery UJ — one accent on the public page:

- **FR-061** [CHANGE]: The public page shall use one accent, the brand's violet #6C63FF (DESIGN.md),
  with its light violet for emphasis; the turquoise second accent and its glow shall not be used.

Delivery UN — one name per action on the public page:

- **FR-062** [CHANGE]: Every link of the public page that leads to creating an account shall read
  «Crear cuenta» («Create account»), instead of «Empezar gratis», «Crear mi cuenta» or «Sign up»;
  the teachers' «Solicitar acceso docente» keeps its own name.

Delivery UT — few type sizes on the public page:

- **FR-063** [CHANGE]: The public page's styles shall set type only in a fixed catalogue of sizes
  (12, 14, 16, 20, 24 and 30 px, with 10 px for the pixel labels alone and headings in clamp)
  instead of the 19 sizes it used.

Delivery UV — support hours on the public page:

- **FR-064** [CHANGE]: The public page's footer shall show the support hours, Monday to Friday,
  7 a.m. to 6 p.m. Colombia time (the landing brief).

Delivery UE — the diagnostic in class:

- **FR-020f** [CHANGE]: Leaving a diagnostic once a question was answered or passed shall ask first
  («¿Salir del diagnóstico? …») and leave only on yes; when the course's diagnostic cannot be
  loaded, the screen shall offer «Reintentar» and «Volver a materias».

Delivery UF — the diagnostic before class:

- **FR-020e** [CHANGE]: The diagnostic shall offer one way to pass a question, «No lo sé», which
  records it as skipped (US3-AS4) and moves to the next one; it shall not offer a second button with
  the same effect.

Delivery UC — the courses screen before class:

- **FR-028y** [CHANGE]: The courses screen shall open on «Mis materias» (until spec 008 VA, «Mis
  matrículas») when the student has an enrolment and on «Explorar» when they have none; a tab the student chooses stays chosen.
- **FR-028z** [CHANGE]: The courses screen shall not offer «Salir» for a course the student is
  enrolled in through a group; for any other enrolment, «Salir» shall ask first («¿Salir de …?»,
  «Sí, salir», «Cancelar») and leave the course only on «Sí, salir».

**Answer update (US1)**

- **FR-001** [AS-IS]: When a student's valid practice answer is processed, the system shall
  compute the expected success as `P = 1 / (1 + 10^((D − R) / 400))`, where R is the student's
  current rating in the item's topic and D the item's current difficulty.
- **FR-002** [AS-IS]: When a valid practice answer is processed, the system shall change the
  student's rating in the item's topic by `32 × (RD / 350) × (result − P)`, with result 1 for correct and 0 for
  incorrect, and RD the student's current uncertainty.
- **FR-003** [AS-IS]: When a valid practice answer is processed, the system shall reduce the
  student's uncertainty to `max(30, RD × 0.95)`.
- **FR-004** [AS-IS]: While a student has no rating for a topic, the system shall start that topic
  from rating 1000 and uncertainty 350, unless the diagnostic set its starting point (FR-020).
  *(Today a stored course-level rating can also be seeded from the diagnostic's course average;
  that path disappears with FR-029a.)*
- **FR-005** [AS-IS]: When a valid practice answer is processed, the system shall change the item's
  difficulty by `32 × ((1 − result) − (1 − P))`. *(Superseded for real accounts by FR-005a and for
  test accounts by FR-008b, delivery UK.)*
- **FR-006** [AS-IS]: The system shall keep the item's uncertainty unchanged by answers.
  *(Superseded by FR-006a, delivery UK; it still holds for test accounts, FR-008b.)*
- **FR-007** [AS-IS]: The system shall record every practice attempt, valid or not.
- **FR-008** [AS-IS]: If a practice answer's response time is outside 3–600 s (inclusive), then
  the system shall leave the student's rating, the student's uncertainty and the item's
  difficulty unchanged.
- **FR-008a** [CHANGE]: If a practice answer carries an explicit response time of 0 s, then the
  system shall treat it as outside the window (FR-008): record the attempt and leave the student's
  rating, the student's uncertainty and the item's difficulty unchanged. Only an absent response
  time is treated as 30 s. *(Today an explicit 0 is read as absent and moves the rating — found
  while pinning FR-008; owner decision 2026-10-07.)*
- **FR-009** [CHANGE]: If a practice answer's response time is outside 3–600 s, then the system
  shall report and record the rating as unchanged (before = after) instead of the change it did
  not apply. *(Default chosen from Principle V; today the response and the attempt log report a
  change that never happened — survey F5.)*
- **FR-010** [AS-IS]: When an answer is processed, the system shall read the rating, compute the
  change and store it as one indivisible step, so that concurrent answers from the same student
  compose as if applied one after another.
- **FR-011** [AS-IS]: When an answer arrives, the system shall take the item's difficulty, topic,
  options and correct answer from its own store, and shall reject an option that is not one of
  the item's options.
- **FR-012** [AS-IS]: When an answer carries a retry key that was already accepted for the same
  answer, the system shall return the stored result without changing anything.
- **FR-012a** [CHANGE]: When an answer carries a retry key, the system shall return the attempt
  values as persisted — before, after and uncertainty — in the first response and in every retry,
  so that the two are identical; the student's stored rating and every later calculation shall
  keep full precision and shall never be derived from those persisted attempt values. *(Today the
  first response rounds the full-precision result while a retry rounds the 4-byte value PostgreSQL
  stored, so near a rounding edge they differ by 0.01 — owner decision 2026-10-07.)*
- **FR-013** [AS-IS]: If a retry key was already accepted for a different answer, then the system
  shall reject the request as a conflict.
- **FR-014** [CHANGE]: The system shall never send the correct option to the client in an exam
  response, nor before the student answers. Once the student has answered a practice item, the
  answer's response shall name that item's correct option, whether the answer was right or wrong,
  and a retry with the same key shall name it too; an item reserved for a teacher's template
  (spec 008 FR-035) shall never reveal it. *(Until delivery UZ no answer response carried it.)*
- **FR-015** [CHANGE]: If awarding achievements fails after an answer, then the system shall log
  the failure and still return the answer's result. *(Today the failure is silently discarded —
  Known Deviation D-3.)*

**Item selection (US2)**

In FR-016 … FR-019, "the student's rating" is the **selection rating**: the topic rating when
practising one topic, or the derived course rating (FR-029a) when practising the whole course.

- **FR-016** [AS-IS]: When the next practice item is requested, the system shall exclude items
  answered correctly in the current session and choose, in order of preference, from: items never
  answered; items failed this session at least 3 questions ago; items answered before.
- **FR-017** [AS-IS]: When choosing among eligible items, the system shall keep items within ±250
  of the student's rating (all items if none qualify), then those with expected success between
  0.40 and 0.75, widening that band by 0.05 per side up to 10 times, then all of them.
  *(While the selection is uncertain, FR-017a sets the band, delivery UK.)*
- **FR-018** [AS-IS]: When several items qualify, the system shall pick at random among those whose
  informativeness `P × (1 − P)` is at least 95 % of the best.
- **FR-019** [AS-IS]: While no eligible item remains and the student's rating is at least 1800,
  the system shall report mastery instead of an item; below 1800 it shall offer the pool again.

**Diagnostic (US3)**

- **FR-020** [AS-IS]: When a diagnostic is submitted, the system shall compute a starting rating per
  topic from 1000, adding +14/−20 (difficulty < 1100), +22/−12 (1100–1449) or +34/−6 (≥ 1450) per
  correct/incorrect answer, ignoring skipped questions, with a floor of 760.
- **FR-021** [AS-IS]: While a topic already has practice attempts, the system shall not overwrite
  its rating with a diagnostic result.

- **FR-020a** [CHANGE]: When a diagnostic result is shown — right after its submission or when the
  student returns to the course — the system shall show one rating figure: the student's current
  rating in that course read through `RatingReadService`, as the display rating and rank label of
  FR-028j, or "pending diagnostic" when the course has no rated topic. The diagnostic's own
  estimate shall not be shown. *(Today it shows «ELO INICIAL»: the average of the diagnostic's
  per-topic values, kept topics included, rounded by the browser, and frozen at submission.)*
- **FR-020b** [CHANGE]: When a diagnostic result is shown, the system shall list each diagnosed topic
  with that diagnostic's correct and total answers and its strength (strong, intermediate, gap),
  with no rating figure per topic. The strengths read «Lo dominas», «Vas bien» and «Por reforzar»
  (owner, 2026-12-12: «Brecha» is not a word a student understands). *(Today each topic shows the diagnostic's value, even where
  FR-021 kept the stored rating.)*
- **FR-020c** [CHANGE]: When a diagnostic result is shown, the system shall know each diagnosed topic
  as **initialized** (this diagnostic set its starting rating, FR-020) or **kept** (it already
  had practice and its rating was not changed, FR-021); only when the outcome is mixed shall the
  screen mark the kept topics, as «Ya practicado» (owner, 2026-12-12: «Inicializado» is not
  student language, and the message already says it). It shall show the message of the
  outcome: all initialized «Esta es tu valoración inicial»; all kept «Tu valoración se mantiene.
  Este diagnóstico te ayuda a identificar qué reforzar»; some of each «Conservamos tu valoración
  en los temas que ya practicaste y establecimos la inicial en los restantes».
- **FR-020d** [CHANGE]: When a diagnostic result is shown, the system shall show a topic with fewer
  than two questions in that diagnostic as **insufficient** («Pocos datos») instead of a strength,
  intermediate or gap, with a note that one question is not enough and practice will measure it,
  reading it from the topic's correct and total answers also for a result stored before this
  rule. The starting rating of FR-020 is unchanged. *(Today one wrong answer marks the topic
  «Brecha» and one right answer «Fortaleza».)* Assumption 2026-12-11, for owner review.

**Teacher-validated procedure (US4)**

- **FR-022** [AS-IS]: When a teacher validates a pending procedure with a grade from 0 to 100, the
  system shall add `(grade − 50) × 0.2` to the student's rating in the item's topic exactly once.
- **FR-023** [AS-IS]: If a grade is outside 0–100, or the teacher does not own the student's group,
  or the submission is not pending, then the system shall not change any rating.
- **FR-024** [AS-IS]: The system shall not change any rating from an AI-proposed procedure score.

Block 7 (delivery B7). A procedure is one student's submission for one item; its **contribution**
is the net amount its gradings actually applied to the rating.

- **FR-024a** [CHANGE]: The system shall keep one procedure per student and item: a resubmission
  updates it, and concurrent first submissions leave one. *(Today nothing enforces it: the
  repositories look up then insert, with no unique constraint.)*
- **FR-024b** [CHANGE]: The system shall keep in the rating exactly one current contribution per
  procedure.
- **FR-024c** [AS-IS]: When a graded procedure is resubmitted, the system shall return it to review and
  keep its contribution in the rating until the next grade.
- **FR-024d** [CHANGE]: When a teacher grades a procedure whose contribution is C with a grade g, the
  system shall apply the correction `(g − 50) × 0.2 − C` to the rating of the item's topic with the
  floor of 0, in one step with the grading, and record the amount actually applied, A; the new
  contribution is C + A. *(Today it adds the full `(g − 50) × 0.2` on every grading.)*
- **FR-024e** [CHANGE]: The system shall record every grading of a procedure — grade, computed delta,
  correction asked, amount applied, contribution after, teacher and time — and shall keep that
  history when the procedure is resubmitted. *(Today a resubmission erases the previous grade and
  no history exists.)*
- **FR-024f** [CHANGE]: The system shall report as a grading's rating effect the amount applied — in the
  grading response, the notification and the student's and teacher's screens — never the computed
  delta. *(Today the response, the notification and the student's card show the computed delta.)*
- **FR-024g** [CHANGE]: If a grading is retried or two gradings of one review arrive at once, then the
  system shall apply one correction and return the same result to each.
- **FR-024h** [CHANGE]: The system shall change no existing rating when block 7 is installed. The
  contribution of every procedure graded before it — validated, or resubmitted and pending — is
  unknown: grading it records the grade and keeps its rating unchanged until it is reviewed one by
  one (B7-P1 as amended 2026-10-18), after a read-only count in production.
- **FR-024i** [CHANGE]: When a student uploads a file that another student already uploaded, for any
  item, the system shall record the procedure as graded 0 and marked as a copy, apply its delta
  `(0 − 50) × 0.2` to the item's topic with the floor of 0 exactly once, as FR-024d does, and
  record the system, not a teacher, as its grader; the teacher sees the procedure marked as a
  copy. A copy's 0 is the grading a teacher's 0 would be, with the same correction, floor and
  contribution, and differs only in its reason: where the contribution is unknown (FR-024h), it
  changes no rating. *(Today the same file for the same item from another student is refused with 409 and
  nothing else happens; across items nothing is checked.)*
- **FR-024j** [CHANGE]: When a student uploads a file they already uploaded for another item, the
  system shall refuse it, tell them it belongs to another exercise, and change nothing.
- **FR-024k** [CHANGE]: When a student uploads for an item the same file they already uploaded for
  it, the system shall refuse it, tell them it was already uploaded, and change nothing — no new
  review and no regrade.
- **FR-024l** [CHANGE]: If a teacher grades a review that a resubmission has replaced, then the
  system shall refuse it, tell the teacher that the student resubmitted, and change nothing; the
  teacher's queue then shows the current submission. *(Today the refusal reads «Procedimiento
  pendiente no encontrado.» and the screen keeps the earlier image.)*
- **FR-024m** [CHANGE]: When a procedure whose exercise is not in the bank — removed after the
  upload, or a free exercise id — is graded, the system shall record the grade, change no rating,
  and record on the procedure the amount applied, 0, not marked as applied. *(Today it is marked
  `elo_applied = 1` with the computed delta.)*

**PvP result (US5)**

- **FR-025** [AS-IS]: When a PvP match finishes, the system shall change each player's rating by
  `24 × (outcome − expected)`, with outcome 1 / 0.5 / 0 for win / draw / loss, exactly once even if
  the match is closed more than once.
- **FR-026** [CHANGE]: When a PvP match's expected outcome is computed, the system shall use each
  player's derived rating for the match's course (FR-029a). *(Today it uses the overall average
  across all courses — survey F4.)*
- **FR-027** [AS-IS]: When the system starts and prepares its data, it shall mark every match still
  active after more than 600 s as abandoned, without changing any rating.

**Reading the rating (US6)**

- **FR-028** [AS-IS]: The system shall hold each rating in exactly one place and derive every
  aggregate from stored ratings (history rule: FR-028e).
- **FR-028a** [CHANGE]: The system shall derive a student's overall rating as the arithmetic mean,
  each course weighted equally, of the course ratings of the courses the student is enrolled in
  that belong to their **current education level and grade** and have at least one rated topic;
  each course rating is the arithmetic mean of that course's existing topic ratings (FR-029a).
  Unrated topics, courses with no rated topic, courses outside the current level and grade, and
  legacy rows (FR-036) are excluded. Course ratings are derived values, not a second source of
  rating state. *(Today: the plain mean of all stored rows, legacy rows included — so a student's
  displayed overall rating and rank may change after migration.)*
- **FR-028b** [CHANGE]: While no course of the student's current level and grade has a rated
  topic, the system shall show the overall rating and rank as "pending diagnostic" instead of a
  number.
- **FR-028c** [CHANGE]: When the student's level or grade changes, the system shall keep the
  ratings of earlier courses unchanged and viewable as history, and shall not present the
  difference between the old and the new overall rating as a rating change or loss.
- **FR-028d** [CHANGE]: When a group ranking is shown (to a student or a teacher), the system shall
  choose **one rating basis** for the whole list, in this order: (1) a course explicitly requested,
  which must exist (else rejected) and which the requester may see — for a student, a course they
  are enrolled in; for a teacher, only via a group they own (else refused); (2) otherwise the
  group's course, if the group has one; (3) otherwise the overall rating (FR-028a). Every
  participant is ranked on that basis (course rating per FR-029a), the basis is returned with the
  list and shown in the UI, and students without a rating on that basis are listed after the rated
  ones as "pending diagnostic", with no numeric rank — never ranked on a different rating. *(Today the group ranking
  averages every past attempt's rating in both engines, and its course filter does not filter —
  research R18.)*
- **FR-028e** [AS-IS]: The system shall show past per-attempt ratings only as history (student
  history, teacher rating history, exports) and shall never derive a current rating from them.
- **FR-028f** [CHANGE]: When a V1 ranking is shown or a student's rank in one is computed,
  the system shall decide **who appears** by the ranking's participation rule and **what they are
  ranked by** from the derived ratings, as follows:

  | Ranking | Who appears | Ranked by |
  |---|---|---|
  | Global | students (of the requested level and grade, when given) with ≥ 1 attempt in the last 7 days | overall rating (FR-028a) |
  | Course | students with ≥ 1 attempt on that course's items in the last 7 days | that course's rating (FR-029a) |
  | Weekly (group) | students of the group with ≥ 1 attempt in the last 7 days | the group basis of FR-028d |
  | Group (V2) | students of the group | the group basis of FR-028d |

  Students without a rating on the basis are listed last as "pending diagnostic", with no numeric
  rank. A student's rank is read from the same ranked list (FR-028h). *(Today these readers rebuild ratings
  from `attempts.elo_after` — research R18.)*
- **FR-028g** [AS-IS]: The system shall keep stored weekly ranking snapshots unchanged as history;
  a snapshot records the rating as it was when it was taken.
- **FR-028h** [CHANGE]: The system shall rank every ranking list by **competition ranking**:
  - ratings on the list's basis are compared after rounding to the **ranking display precision**,
    which is **whole numbers** — the same value every ranking surface displays (FR-028i);
  - equal rounded ratings share a rank, and the next distinct rating takes the rank equal to one
    plus the number of students ranked above it (1, 2, 2, 4);
  - attempt count is never a tie-breaker;
  - within a tie, display order is by lower user id — this never changes the shared rank;
  - pending-diagnostic students follow all rated ones, ordered by lower user id, with no numeric
    rank.

  A student's rank anywhere (list entry, own position) is the rank of their entry in that same
  list. *(Today ties fall in database order, which differs between engines, and tied students get
  different positions.)*
- **FR-028i** [CHANGE]: The system shall keep full precision in stored ratings, in rating updates
  and in every intermediate average (topic → course → overall), and shall round only a final
  derived rating that is compared in a ranking or displayed with a rank label, to a whole number,
  with a single backend rule: round half up on the value's decimal representation
  (1199.5 → 1200, 1200.5 → 1201, 1200.4999 → 1200). A ranking entry's rank label derives from that
  same displayed whole number. Clients display the returned value as given and never round it
  themselves. Stored ratings and uncertainties keep the same 8-byte floating-point precision on
  both databases, so a stored value displays the same number and label on each (999.4999999 →
  999, "Plata II"). *(Today the API
  returns 2 decimals, Python's `round` rounds half to even, every screen rounds again with
  `Math.round`, and PostgreSQL stores ratings as 4-byte `REAL`, turning 999.4999999 into 999.5.)*
- **FR-028j** [CHANGE]: Wherever a current rating is shown together with its rank label — student
  stats (overall and per course), teacher dashboard and student report, group and V1 rankings,
  the rank badge — the system shall return the **display value** (FR-028i) with the rating and
  derive the rank label from that same display value, never from the full-precision rating; the
  full-precision value stays available for calculations and is not displayed. Example: an overall
  rating of 999.6 is shown as 1000 with "Plata I"; 999.4 as 999 with "Plata II"; 999.5 as 1000
  with "Plata I". *(Today the label is computed from the full-precision value while the screen
  rounds it, so 999.6 shows "1000" next to "Plata II".)*
- **FR-028k** [CHANGE]: The system shall define a student's **catalogue** from their education
  level and, for semillero, their grade: for universidad, colegio and concursos, every course of
  that level's block; for semillero with grade *g* (6–11), exactly the semillero courses of grade
  *g* (those whose id ends in `_semillero_g`, and the olympiad course `olimpiada_g` — spec 008
  FR-037, 2026-12-01); for semillero without a grade, no course. The
  catalogue offered to the student and the "current level and grade" of FR-028a are the same set,
  computed by one domain rule. *(Today: a semillero student with a grade is offered no course,
  because the catalogue looks for a block `Semillero g°` that no course has; one without a grade
  is offered all 36 courses and has every grade's courses counted as current.)*
- **FR-028l** [CHANGE]: When a student joins a group through a single-use invitation of the group
  (FR-028q), the system shall enrol them in the group's course even if it is outside their
  catalogue — provided a semillero student has a grade — and shall change neither the student's
  level nor their grade; the invited course shall not become part of the catalogue, so it never
  counts toward the overall rating (FR-028a) while the student keeps access to practise it. When
  the student's courses are listed, the system shall list such a course among their enrolments,
  marked as outside the catalogue, and shall not offer it in the catalogue to explore. *(Today: `POST /api/student/enroll-by-code`
  answers 500 for every valid code on both engines — it reads the group's id under a key the
  repositories do not return; the rule does not check a semillero student's grade; and the course
  list returns only the catalogue, so a course reached by invitation appears on no screen.
  Amended 2026-10-15, delivery INV: until then the group had one reusable invitation code.)*
- **FR-028m** [CHANGE]: The system shall reject a registration as a semillero student without a
  grade from 6 to 11, and shall reject any enrolment request — other than through an invitation
  (FR-028l) — for a course outside the student's catalogue, on every level. *(Today: both are
  accepted; only the screens keep students to their catalogue.)* Registration and enrolment belong
  to identity and access: these two rules are stated here because they decide the catalogue, and
  move to spec 004 when it is written.
- **FR-028n** [CHANGE]: When the schema is migrated, the system shall check, without changing it,
  that the `courses.block` constraint accepts the four blocks (`Universidad`, `Colegio`,
  `Concursos`, `Semillero`). If it does, the system shall issue no DDL for it and shall keep any
  extra value it already allows. If it does not, the system shall stop the migration with an
  error that names the missing values, before any change to that constraint or table, and shall
  never drop, re-add or rebuild them automatically (AGENTS R8, R17). A new database is created
  with a constraint that accepts the same set on both engines. *(Today: PostgreSQL drops and
  re-adds the constraint on every migration; SQLite rebuilds the table when its probe fails,
  leaving the other tables' foreign keys pointing at a dropped table.)* Persistence belongs to
  spec 002; this rule is stated here because the catalogue depends on it, and moves there.
- **FR-028o** [CHANGE]: While a semillero student has no grade, the courses screen shall show the
  notice «Necesitamos registrar tu grado para mostrar tus cursos. Contacta a tu docente o al
  administrador.» in place of the empty catalogue, shall keep listing the courses the student is
  already enrolled in (FR-028l) with their access to practise, and shall offer no way to set the
  grade. *(Today: such a student is offered all 36 semillero courses.)*

**Single-use invitations (delivery INV, User Story 10)**

- **FR-028p** [CHANGE]: When the teacher of a group asks for invitations to it, the system shall
  create from 1 to 50 at once, each a single-use token of 10 characters drawn at random from
  `ABCDEFGHJKMNPQRSTUVWXYZ23456789` (no 0, O, 1, I or L), unique among all invitations, shown as
  `XXXXX-XXXXX`, and expiring a fixed number of days after its creation — a server setting, 30 by
  default. Only that teacher, while an approved and active teacher, shall create them; another
  teacher, an admin or a student shall be refused without the answer revealing whether the group
  exists. *(Today: the teacher generates one reusable code per group, `groups.invite_code`, and
  generating again replaces it.)*
- **FR-028q** [CHANGE]: When a student redeems an invitation that is unused, not revoked and not
  expired, the system shall, as one indivisible step, mark it used by that student at that time and
  enrol them in the group's course with the group (FR-028l). Of simultaneous redemptions of one
  invitation exactly one shall succeed; the others are refused as used (FR-028r). The system shall
  read what the student typed ignoring letter case, spaces and hyphens. *(Today: any number of
  students join with the same code.)*
- **FR-028r** [CHANGE]: If a student redeems an invitation that does not exist, was revoked, or
  belongs to a group whose teacher is no longer an approved, active teacher, then the system shall
  refuse it with «Código de invitación inválido.» (HTTP 404); one already used, with «Este código ya
  fue usado. Pide uno nuevo a tu docente.» (409); one past its expiry, with «Este código venció.
  Pide uno nuevo a tu docente.» (410). A refused redemption changes nothing.
- **FR-028s** [CHANGE]: If the student cannot join the group — a semillero student without a grade
  (FR-028l; 403 with today's message), a group without a course (400, «El grupo no tiene un curso
  asignado.»), a student already enrolled in the group's course with that group (409, «Ya estás en
  este grupo.»), or an account that is not a student (403) — then the system shall refuse the
  redemption and leave the invitation unused, so it can still be given to someone else. A semillero
  student without a grade is refused before the invitation is read.
- **FR-028t** [CHANGE]: The system shall let the teacher of a group list its invitations, newest
  first, each with its token, its state — unused, used, expired or revoked — its expiry and, for a
  used one, when it was used and the student's public name (spec 004 FR-023); and revoke an unused,
  unexpired one, which is then refused as invalid (FR-028r). A used, expired or revoked invitation
  cannot be revoked (409). Another teacher or an admin shall be answered "not found" (404) for the
  group and its invitations, and a student refused (403), with nothing changed. The teacher's screen
  shall state, from the server setting, that each invitation serves one student and when an unused
  one expires.
- **FR-028u** [CHANGE]: The system shall stop accepting a group's reusable invitation code: a code
  stored in `groups.invite_code` shall be refused like an unknown invitation (FR-028r), and the API
  shall neither generate it nor return it with a group. The column is kept (AGENTS R8) and V2 no
  longer reads or writes it; invitations live in a new table, created by an additive, idempotent
  migration on both engines. *(V1, frozen, keeps its own code screens — § Out of Scope.)*
**Enrolment with a teacher (delivery TCH, User Story 11)**

- **FR-028v** [CHANGE]: When a student asks to enrol in a course of their catalogue (FR-028m), the
  system shall enrol them only if the teacher of their group reviews that course — the student has
  a group, its teacher is an approved, active teacher, and the group has no course or has that
  course — and shall record the enrolment with that group, without changing the student's group,
  so that the course's procedures reach that teacher (spec 006 FR-050). Otherwise the system shall
  refuse with «Pide a tu docente una invitación para este curso.» (HTTP 403) and change nothing; a
  teacher's invitation (FR-028l) stays the way into any other course. A group named in the request
  shall be ignored, and a request for a course the student is already enrolled in shall change
  nothing. *(Today: the catalogue enrols any student in any course of their catalogue with no
  group, so a procedure in a course other than the group's own reaches no teacher.)*
- **FR-028w** [CHANGE]: When the student's courses are listed, the system shall state for each one
  whether a catalogue enrolment would be accepted by FR-028v, and the courses screen shall offer
  «Matricularme» only for those; for any other catalogue course the student is not enrolled in, it
  shall say «Con invitación de tu docente» and lead to the invitation tab. A refused enrolment
  shall be shown with the server's message. *(Today: every catalogue course offers «Matricularme»,
  and a refused enrolment shows nothing.)*

- **FR-028x** [CHANGE]: When a teacher asks to add the students of one of their groups to another
  of their groups that has a course, the system shall enrol each active, non-test student the
  first group lists (main group or enrolment through it) in the second group's course with that
  group, as a redeemed invitation enrols (FR-028q), skipping a semillero student without a grade
  and counting a student already enrolled with that group; it shall answer the counts added,
  already members and skipped. A group not of that teacher, as source or target, or a target
  without a course shall be 404 and enrol no one. The group's panel shall offer it beside the
  invitations.
- **FR-029** [CHANGE]: The system shall store every rating change — practice answer, diagnostic,
  procedure — under the **course and topic of the item involved**, identified by the course's
  stable identifier and the topic within it. There is one stored rating per student, course and
  topic, and no other stored rating. A topic shared by several courses (e.g. "Geometría" in grades
  6–9 and university) is a separate rating in each course. A topic label may equal a course name;
  identity never depends on labels being distinct. *(Today: course name in V1, topic or course id in V2
  practice, topic for procedures and diagnostic, course id for PvP, all in one store keyed by a
  single name — Known Deviation D-1.)*
- **FR-029a** [CHANGE]: Where a rating is needed for a whole course (course-wide practice
  selection, PvP expected outcome, course display), the system shall derive it as the average of
  the student's topic ratings in that course, and shall never store it; with no rated topic it
  uses 1000 for selection, and displays "pending diagnostic". A student with no rated topic does
  not enter the course's League (spec 007 FR-020), so 1000 drives a PvP expectation only for a
  player whose rated topics disappear between entering the lobby and the match's formation.
  Practice, procedures and PvP in one course never change a rating in another course.
  *(Amended 2026-10-27 with spec 007 delivery G1, owner decision O-G11.)*
- **FR-029b** [CHANGE]: When a PvP result is applied, the system shall add the player's PvP delta
  to every topic rating that player has in the match's course, so the derived course rating moves
  by exactly that delta.
- **FR-029c** [CHANGE]: A student with no rating in the subject does not enter the League (spec 007
  FR-020); `no_rated_topics` remains only for a player whose rated topics disappear during a
  match. If a PvP player has no rated topic in the match's course, then the system
  shall leave that player's ratings unchanged, persist an applied delta of 0 for that player with
  the reason `no_rated_topics`, report that applied delta (not the computed one) in the match
  result, and apply the opponent's delta normally. Match completion stays idempotent (FR-025).
  *(Amended 2026-10-27 with spec 007 delivery G1, as approved by the owner on 2026-10-20.)*
- **FR-030** [CHANGE]: When a predicted rating change is shown before answering, the system shall
  show the change the engine will apply (FR-002) for that student's current topic rating and
  uncertainty. *(Today the preview uses its own K of 32/24 — Known Deviation D-2.)*
- **FR-031** [CHANGE]: The system shall map a rating to a rank with one scale, defined once and
  used by every V2 surface (student, teacher, home page): the 16 levels "Aspirante → Leyenda
  Suprema" currently served by the student API. *(Today five scales coexist: that one; 16
  different levels in V1; 7 levels "Hierro → Maestro" on teacher screens; 8 tiers "Plata I →
  Maestro" on the home page; 4 diagnostic leagues.)*
- **FR-031a** [CHANGE]: When a diagnostic result is shown, the system shall show as its league the
  rank label of the student's current course rating (FR-031), and shall not show the
  diagnostic's own placement league. *(Until 2026-10-13 it labelled the starting point with its
  own league — Bronce / Plata / Oro / Diamante — presented as a placement; block 5 superseded it.
  The API keeps returning that estimate and league as a record of the diagnostic.)*
- **FR-032** [AS-IS]: The system shall not change any rating from an exam submission.

**Legacy ratings (one-time reconciliation, FR-029)**

Every rating stored before this spec is a **legacy row**: keyed by a single name that may be a
topic, a course id or a course name, and ambiguous when a course name equals a topic name. A row
is attributed to a course only by evidence: practice attempts recorded under that row's key on
items of that course, or the student's diagnostic for that course.

- **FR-033** [CHANGE]: When legacy ratings are reconciled, the system shall leave every rating
  already stored under a course and topic unchanged.
- **FR-034** [CHANGE]: When legacy ratings are reconciled, the system shall create a rating for a
  course and topic that has none only if that context is **eligible** — the student practised that
  topic in that course or took that course's diagnostic — starting it from the first available
  source: (a) the legacy row keyed by that topic's label, if the student has practice attempts
  under that key on items of that course or took that course's diagnostic; otherwise (b) the
  legacy row for that course (FR-035), if the student practised that topic in that course. The
  new rating takes the source row's value and uncertainty. Eligibility shows that a context may
  receive a value; it does not prove what the legacy value originally meant.
- **FR-034a** [CHANGE]: The system shall mark every rating created by reconciliation as an
  **approximate baseline** and record its provenance (which legacy row, which rule, when). It
  shall never present such a rating as an exact recovery of past history.
- **FR-034b** [CHANGE]: If no eligible context can be established for a legacy row, then the system
  shall keep that row unassigned and shall not create any rating from it; that student's ratings
  in the affected courses start from the diagnostic (FR-020).
- **FR-035** [CHANGE]: If a student has both a course-id row and a course-name row for the same
  course, then the system shall use the one updated most recently (the course-id row on a tie);
  the system shall never add or average two legacy rows.
- **FR-036** [CHANGE]: The system shall keep legacy rows stored but exclude them from every rating
  read, derived course rating, overall rating and rank; reconciliation shall not replay historical
  attempts, and running it again shall change nothing.

**Practice access (follow-up F-4)**

- **FR-037** [CHANGE]: When a student asks for the next practice item of a course, or for a
  course's diagnostic (its status or its questions), the system shall serve it only if the
  student is enrolled in that course — whether they enrolled from their level's courses or
  through a teacher's invitation code; otherwise it shall refuse the request as forbidden
  (HTTP 403) and serve no item.
  *(Today: any course is served.)*
- **FR-037a** [CHANGE]: When a student submits a practice answer or a diagnostic, the system shall
  check that the student is enrolled in the course of the answered item — for a diagnostic, the
  diagnosed course — before reading for update or writing any rating, attempt, item difficulty,
  retry record or diagnostic result; if the student is not enrolled, it shall refuse the request
  as forbidden (HTTP 403) and change nothing. The check comes before a retry-key replay (FR-012a).
  *(Today: the answer is stored and sets a rating in a course the student never joined.)*

### Key Entities

- **Topic rating**: a student's level in one topic of one course — value, uncertainty (30–350),
  last update. The only stored rating state (FR-029).
- **Legacy row**: a rating stored before this spec under a single ambiguous name; kept, never read
  as a rating (FR-036).
- **Rating provenance**: for a topic rating, how it started — diagnostic, practice, or legacy
  approximate baseline (with source row and rule, FR-034a).
- **Course rating**: derived average of the student's topic ratings in a course; never stored.
- **Overall rating**: derived mean of the student's course ratings (FR-028a); never a source of
  state.
- **Item difficulty**: an item's level on the same scale; moves with every valid answer.
- **Attempt**: log of one practice answer — correctness, time, rating before/after, validity,
  retry key. History, not state.
- **Diagnostic result**: per-course record that a diagnostic was taken, with its starting point.
- **Procedure submission**: a teacher's grade and the rating change it produced, applied once.
  With block 7: one per student and item, with its current contribution (FR-024b).
- **Procedure grading record**: one grading of a procedure — grade, computed delta, correction,
  amount applied, contribution after, teacher, time (FR-024e).
- **PvP match**: two players, scores, status (active / finished / abandoned), changes applied once.
- **Group invitation**: a single-use token to join one group's course — its group, who created it
  and when, its expiry, who used it and when, and whether it was revoked (FR-028p … FR-028u).
- **Rank**: a label derived from a rating (FR-031).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: For 100 % of the acceptance scenarios above, an automated check reproduces the
  stated numbers. Every scenario whose outcome depends on stored data runs against both supported
  databases with identical results; scenarios that exercise only domain rules or response shapes
  run once.
- **SC-002**: 0 rating changes are produced by answers outside the 3–600 s window, by exams, or by
  AI-proposed scores.
- **SC-003**: Retrying any accepted answer, procedure validation or match close changes ratings
  0 times beyond the first.
- **SC-004**: With 8 simultaneous answers from one student, the final rating equals the
  one-after-another result in 100 % of runs.
- **SC-005**: For any student, the overall rating and rank shown are identical on every V2 screen
  that shows them (V1 keeps its own labels — research R16).
- **SC-006**: The predicted change shown before an answer equals the applied change to within 0.1
  points.
- **SC-007**: After this spec is implemented, every new rating change lands on a topic, and 0
  legacy rows contribute to any rating, average or rank shown.
- **SC-008**: Running the reconciliation a second time changes 0 ratings; no student's existing
  topic rating changes because of it.
- **SC-009**: After delivery TCH, 0 enrolments are created from the catalogue without a group
  whose approved, active teacher reviews the course.

## Assumptions

- Formulas, constants (K = 32 practice, 24 PvP, 32 items; RD 350 → 30, ×0.95; window 3–600 s;
  band 0.40–0.75; mastery 1800) are pinned as they are. Changing any of them is a new `[CHANGE]`.
- V1 is frozen: its writer must follow FR-029 (a data-integrity fix — today it writes under the
  course name), but V1 screens are not required to follow FR-030 or FR-031.
- Legacy rows (D-1) are reconciled once per FR-033 … FR-036. Where
  and when the reconciliation runs is a plan decision, constrained by additive-only migrations
  (Principle IV). "Updated most recently" uses the row's last-update time.
- FR-009 and FR-026 use the default implied by the constitution; `/speckit-clarify` may overturn
  them.
- Unused rating code (`calculate_dynamic_k`, `update_elo`, the always-1.0 impact modifier) is
  removed when this area is refactored (constitution VII); it is not behaviour, so no FR covers it.
- Delivery DXE: the minimum of two questions per topic (FR-020d) is an assumption taken while the
  owner was away (2026-12-11). Changing it is one constant (`_DIAG_MIN_PER_TOPIC` in
  `api/routers/student.py`) and the label text.
- Delivery INV: an unused invitation expires after 30 days, the recommended default; the owner gave
  no period. Changing it is a server setting (`INVITATION_TTL_DAYS`), not a change of this spec.

## Pending Owner Decisions (delivery B7)

| # | Question | Recommendation |
|---|---|---|
| B7-P1 | Procedures graded before block 7 store the computed delta, and a resubmission erased earlier grades: their contribution cannot always be known. Which baseline does their next regrade use? | First a read-only count in production: graded procedures, and those whose topic rating could have hit 0 at grading. Use the stored delta as the contribution where the floor cannot have applied; leave the rest unchanged until reviewed one by one. **Decided** (owner, 2026-10-14). **Amended** (owner, 2026-10-18): the stored delta does not identify the effect on production's rating, so every procedure graded before block 7 is unknown (FR-024h). |
| B7-P2 | After a penalty the floor limited (rating 3, grade 0: −3 applied), may a regrade with the same grade apply the remainder (−7) once the rating allows it? | Yes: FR-024d keeps the contribution equal to the latest grade's delta; "same grade" then means the same contribution, not "no change". **Decided** (owner, 2026-10-14). |
| B7-P3 | May a teacher regrade a graded procedure without a resubmission? | Not in block 7: a regrade follows a resubmission, as today's review queue does. **Decided** (owner, 2026-10-14): the regrade comes with the new submission. |
| B7-P4 | If production already holds two procedures for one student and item, how are they merged before FR-024a's constraint? | **Replaced** (owner, 2026-10-14) by the rules for a file already uploaded (FR-024i … FR-024k). The read-only count before the constraint stays, as an operational step. |

## Out of Scope *(mandatory)*

- Redesigning the rating model (Glicko/Elo variants, dynamic K, item uncertainty that shrinks —
  survey F9). This spec pins the current model.
- PvP lobby, matchmaking and realtime events — spec 007. Follow-up recorded for spec 007: whether
  a player with no rated topic in a course should be eligible for matchmaking (see FR-029c) —
  resolved by spec 007 FR-020 (delivery G1): they are not.
- Procedure upload, AI review and the teacher review UI — spec 006 (only the rating effect is here;
  block 7's resubmission flow is here only for its rating effect and its history; the rules for a
  file already uploaded, FR-024i … FR-024k, are here because block 7 delivers them).
- Course map node unlocking and the 1250 "completed" threshold — spec 003 (it reads ratings
  defined here).
- Access to exams, the course map and lessons (`/exam/start`, `/map/{course}`, the lesson
  endpoints): exams change no rating (FR-032) and the map and lessons belong to spec 003; F-4
  does not check them.
- Badge/achievement rules themselves (only their failure handling, FR-015).
- New features or screens in V1.
- Changing a student's grade after registration (promotion) — spec 004 (FR-028c defines what it
  does to ratings).
- V1's invitation screens (delivery INV). V1 is frozen and is disconnected at the switch
  (`specs/004-identity/plan-e2.md`); while it runs, its teacher «Generar código» and its student
  «Código de invitación» tab still write and read `groups.invite_code`, so a reusable code still
  enrols students there. Changing V1 for it is not one of the two cases the constitution allows
  (§ Stack); if V1 must stop too, that is a decision for the owner.

- A repair of the enrolments without a group made before delivery TCH: production holds only
  demo accounts (owner, 2026-10-21).

## Traceability *(mandatory)*

**Automated tests are explicitly required for every functional requirement and acceptance
scenario. Reuse adequate existing tests; create or strengthen tests where coverage is missing.**

Each row cites collected pytest node ids (`path::test`, parametrised cases included) and Playwright
titles (`file › title`). Scenarios proven through the API on one engine also cite the two-engine test
of their storage behaviour (SC-001). Filled by T069 on 2026-10-07. Since 2026-10-13 each row names
its delivery (§ Deliveries). The US4-AS3 and US4-AS5 rows, crossed until then, were swapped to
match the scenarios' text.

| Requirement / Scenario | Delivery | Test |
|---|---|---|
| FR-005a | UK | `tests/unit/application/test_spec001_service_pins.py::test_spec001_uk_answer_moves_the_item_by_its_uncertainty`<br>`tests/unit/domain/test_spec001_domain.py::test_spec001_uk_item_moves_by_its_uncertainty`<br>`tests/integration/test_spec001_uk_calibration_net.py::test_spec001_uk_a_real_wrong_answer_moves_a_new_item_twice_as_fast` |
| FR-006a | UK | `tests/unit/application/test_spec001_service_pins.py::test_spec001_uk_answer_moves_the_item_by_its_uncertainty`<br>`tests/integration/test_spec001_uk_calibration_net.py::test_spec001_uk_a_real_wrong_answer_moves_a_new_item_twice_as_fast` |
| FR-008b | UK | `tests/unit/application/test_spec001_service_pins.py::test_spec001_uk_a_test_account_moves_only_its_own_rating`<br>`tests/integration/test_spec001_uk_calibration_net.py::test_spec001_uk_a_test_account_leaves_the_item_as_it_was`<br>`tests/integration/test_spec001_uk_calibration_net.py::test_spec001_uk_recalibration_rows_leave_test_accounts_out` |
| FR-017a | UK | `tests/unit/domain/test_item_selector.py::test_spec001_uk_selection_band_is_easier_while_the_rating_is_uncertain`<br>`tests/unit/application/test_spec001_service_pins.py::test_spec001_uk_a_new_student_is_served_easier_items` |
| FR-051 | UD | `frontend/e2e/teacher-functions.spec.ts › copia todos los códigos sin usar de una vez (FR-051)`<br>`frontend/e2e/spec001-invitations.spec.ts › El docente genera invitaciones, ve sus estados, copia y anula (US10-AS1, FR-028t)` |
| FR-052 | UD | `frontend/e2e/teacher-functions.spec.ts › el grupo muestra el nombre del curso y uno nuevo se abre al crearlo (FR-052)` |
| FR-053 | UG | `frontend/e2e/more-functions.spec.ts › el código activado nombra la materia por su nombre (FR-053)`<br>`frontend/e2e/more-functions.spec.ts › al matricularse, solo espera el botón que se tocó (FR-053)` |
| FR-054 | UG | `frontend/e2e/more-functions.spec.ts › si no carga, el aviso trae el botón para reintentar (FR-054)` |
| FR-055 | UL | `frontend/e2e/landing-copy.spec.ts › la portada da la cifra de preguntas de hoy, sin «calibradas» (FR-055)`<br>`frontend/e2e/landing-copy.spec.ts › la entrada da la misma cifra y el registro no ofrece «Concursos» (FR-055, FR-056)` |
| FR-056 | UL | `frontend/e2e/landing-copy.spec.ts › la portada no ofrece los concursos (FR-056)`<br>`frontend/e2e/landing-copy.spec.ts › la entrada da la misma cifra y el registro no ofrece «Concursos» (FR-055, FR-056)` |
| FR-057 | UA | `frontend/e2e/landing-a11y.spec.ts › el texto secundario se lee en tema oscuro (FR-057)`<br>`frontend/e2e/landing-a11y.spec.ts › el texto secundario y los acentos se leen en tema claro (FR-057)` |
| FR-058 | UA | `frontend/e2e/landing-a11y.spec.ts › ningún texto de la portada queda por debajo de 10 px (FR-058)` |
| FR-059 | UA | `frontend/e2e/landing-a11y.spec.ts › con menos movimiento, la cinta y los chips quedan quietos (FR-059)` |
| FR-060 | UA | `frontend/e2e/landing-a11y.spec.ts › el selector de idioma dice cuál está elegido (FR-060)` |
| FR-061 | UJ | `frontend/e2e/landing-design.spec.ts › el acento es el violeta de la marca y no queda turquesa (FR-061)` |
| FR-062 | UN | `frontend/e2e/landing-design.spec.ts › todos los botones para crear la cuenta se llaman «Crear cuenta» (FR-062)` |
| FR-063 | UT | `frontend/e2e/landing-design.spec.ts › los estilos de la portada usan solo los tamaños del catálogo (FR-063)` |
| FR-064 | UV | `frontend/e2e/landing-design.spec.ts › el pie muestra el horario de soporte (FR-064)` |
| FR-020f | UE | `frontend/e2e/student-functions.spec.ts › salir con el diagnóstico empezado pregunta antes (FR-020f)`<br>`frontend/e2e/student-functions.spec.ts › si la materia no carga, ofrece reintentar o volver (FR-020f)` |
| FR-020e | UF | `frontend/e2e/screens-fixes.spec.ts › ofrece «No lo sé» y no un «Saltar» que hace lo mismo (FR-020e)` |
| FR-028y | UC | `frontend/e2e/class-screens.spec.ts › con matrículas abre en «Mis matrículas»; sin ninguna, en «Explorar» (FR-028y)`<br>`frontend/e2e/f1-catalogue.spec.ts › Un curso por invitación solo aparece en Mis matrículas (FR-028l)` |
| FR-028z | UC | `frontend/e2e/class-screens.spec.ts › la materia del grupo no tiene «Salir»; otra lo pregunta antes (FR-028z)` |
| US1-AS1 | S1 | `tests/unit/domain/test_spec001_engine_pins.py::test_spec001_new_topic_answer_from_defaults`<br>`tests/unit/application/test_spec001_service_pins.py::test_spec001_uk_answer_moves_the_item_by_its_uncertainty`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_answer_writes_only_the_items_course_topic` |
| US1-AS2 | S1 | `tests/unit/domain/test_spec001_engine_pins.py::test_spec001_new_topic_answer_from_defaults`<br>`tests/unit/application/test_spec001_service_pins.py::test_spec001_uk_answer_moves_the_item_by_its_uncertainty`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_answer_writes_only_the_items_course_topic` |
| US1-AS3 | S1 | `tests/integration/test_elo_single_source.py::test_an_invalid_attempt_does_not_move_the_rating`<br>`tests/integration/test_spec001_repository_pins.py::test_spec001_response_time_window_is_inclusive` |
| US1-AS4 | S1 | `tests/api/test_spec001_answer_pins.py::test_spec001_retry_with_the_same_key_returns_the_stored_result`<br>`tests/integration/test_spec001_answer_retry.py::test_spec001_retry_returns_the_persisted_attempt_and_applies_once`<br>`tests/integration/test_postgres_production_guards.py::test_postgres_concurrent_answer_retry_has_one_effect` |
| US1-AS5 | S1 | `tests/api/test_spec001_answer_pins.py::test_spec001_same_key_for_another_answer_is_a_conflict`<br>`tests/integration/test_postgres_production_guards.py::test_postgres_concurrent_answer_retry_has_one_effect` |
| US1-AS6 | S1 | `tests/integration/test_elo_single_source.py::test_concurrent_answers_on_the_same_item_compose_serially` |
| US1-AS7 | S1 | `tests/api/test_student.py::TestAnswer::test_ignores_tampered_item_data`<br>`tests/api/test_student.py::TestAnswer::test_invalid_answer_context_has_no_side_effects`<br>`tests/api/test_student.py::TestAnswer::test_answer_without_legacy_item_data` |
| US2-AS1 | S1 | `tests/unit/domain/test_spec001_engine_pins.py::test_spec001_selection_keeps_the_zdp_window_and_the_probability_band` |
| US2-AS2 | S1 | `tests/unit/domain/test_item_selector.py::test_spec001_band_widens_by_005_up_to_10_steps_then_whole_pool` |
| US2-AS3 | S1 | `tests/unit/application/test_spec001_service_pins.py::test_spec001_failed_item_returns_after_three_questions` |
| US2-AS4 | S1 | `tests/unit/application/test_spec001_service_pins.py::test_spec001_item_correct_this_session_is_never_offered` |
| US2-AS5 | S1 | `tests/unit/application/test_spec001_service_pins.py::test_spec001_exhausted_pool_mastery_threshold`<br>`tests/unit/application/test_spec001_service.py::test_spec001_selection_rating_is_topic_or_course` |
| US3-AS1 | S1 | `tests/api/test_spec001_answer_pins.py::test_spec001_diagnostic_correct_at_1200_and_a_skipped_answer`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_diagnostic_writes_course_topic_baselines`<br>`tests/unit/domain/test_spec001_domain.py::test_spec001_diagnostic_baseline` |
| US3-AS2 | S1 | `tests/api/test_spec001_answer_pins.py::test_spec001_diagnostic_floor_is_760`<br>`tests/unit/domain/test_spec001_domain.py::test_spec001_diagnostic_baseline` |
| US3-AS3 | S1 | `tests/integration/test_elo_single_source.py::test_diagnostic_baseline_survives_until_the_first_practice`<br>`tests/api/test_student.py::test_first_practice_uses_diagnostic_rating` |
| US3-AS4 | S1 | `tests/api/test_spec001_answer_pins.py::test_spec001_diagnostic_correct_at_1200_and_a_skipped_answer`<br>`tests/unit/domain/test_spec001_domain.py::test_spec001_diagnostic_baseline` |
| US3-AS5 | B5 | `tests/integration/test_spec001_diagnostic_result.py::test_spec001_first_diagnostic_is_all_initialized`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — todos inicializados (US3-AS5) (FR-020a–c, FR-031a)` |
| US3-AS6 | B5 | `tests/integration/test_spec001_diagnostic_result.py::test_spec001_retaken_diagnostic_keeps_a_practised_topic_mixed`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — conservados e inicializados (US3-AS6) (FR-020a–c, FR-031a)` |
| US3-AS7 | B5 | `tests/integration/test_spec001_diagnostic_result.py::test_spec001_returning_to_the_course_shows_the_current_rating` |
| US3-AS8 | B5 | `tests/integration/test_spec001_diagnostic_result.py::test_spec001_retaken_diagnostic_with_every_topic_practised_keeps_all`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — todos conservados (US3-AS8) (FR-020a–c, FR-031a)` |
| US3-AS9 | DXE | `tests/integration/test_spec001_diagnostic_evidence.py::test_spec001_one_question_is_not_a_gap_nor_a_strength`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — conservados e inicializados (US3-AS6) (FR-020a–c, FR-031a)` |
| US3-AS10 | DXE | `tests/integration/test_spec001_diagnostic_evidence.py::test_spec001_two_questions_are_rated` |
| US4-AS1 | S1 | `tests/integration/test_spec001_repository_pins.py::test_spec001_validated_grade_adds_grade_minus_50_times_02`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_procedure_grade_bumps_the_items_course_topic_once`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_procedure_grade_creates_an_absent_row_and_floors_at_zero` |
| US4-AS2 | S1 | `tests/integration/test_elo_single_source.py::test_a_validated_procedure_delta_is_applied_exactly_once` |
| US4-AS3 | S1 | `tests/integration/test_spec001_repository_pins.py::test_spec001_ai_proposed_score_changes_no_rating` |
| US4-AS4 | S1 | `tests/api/test_procedure_grading.py::test_other_teacher_cannot_grade_or_view_submission`<br>`tests/api/test_procedure_grading.py::test_reassignment_between_lookup_and_update_prevents_grading` |
| US4-AS5 | S1 | `tests/integration/test_spec001_repository_pins.py::test_spec001_grade_out_of_range_changes_nothing` |
| US5-AS1 | S1 | `tests/unit/domain/test_spec001_engine_pins.py::test_spec001_pvp_equal_ratings_win_and_draw`<br>`tests/unit/domain/test_spec001_domain.py::test_spec001_pvp_deltas` |
| US5-AS2 | S1 | `tests/integration/test_pvp_repository.py::TestPvpStateSurvivesTheProcess::test_closing_a_match_twice_applies_the_delta_once`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_pvp_delta_reaches_every_rated_topic_once` |
| US5-AS3 | S1 | `tests/integration/test_pvp_repository.py::TestPvpStateSurvivesTheProcess::test_matches_orphaned_by_a_restart_are_closed`<br>`tests/integration/test_pvp_repository.py::TestPvpStateSurvivesTheProcess::test_a_live_match_is_left_alone` |
| US5-AS4 | S1 | `tests/integration/test_spec001_repository_pins.py::test_spec001_practice_after_pvp_starts_from_the_post_match_rating` |
| US5-AS5 | S1 | `tests/integration/test_spec001_course_topic_store.py::test_spec001_pvp_delta_reaches_every_rated_topic_once`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_pvp_player_without_rated_topics_gets_zero` |
| US6-AS1 | S1 | `tests/unit/domain/test_spec001_domain.py::test_spec001_overall_rating`<br>`tests/unit/application/test_spec001_rating_read_service.py::test_spec001_overall_is_the_mean_of_course_ratings`<br>`tests/api/test_spec001_api.py::test_spec001_stats_overall_is_the_mean_of_current_courses`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_every_ranking_reads_the_canonical_rating` |
| US6-AS2 | S1 | `tests/api/test_spec001_api.py::test_spec001_preview_equals_the_applied_change`<br>`frontend/e2e/spec001-ratings.spec.ts › Práctica muestra la previsión que envía la API (US6-AS2)` |
| US6-AS3 | S1 | `tests/api/test_spec001_api.py::test_spec001_number_and_label_agree_on_every_surface`<br>`tests/api/test_spec001_api.py::test_spec001_meta_ranks_is_public_and_ascending`<br>`frontend/e2e/spec001-ratings.spec.ts › Panel docente usa display_rating y rank_label de la API (US6-AS3, FR-028j)` |
| US6-AS4 | S1 | `tests/api/test_spec001_answer_pins.py::test_spec001_exam_submission_changes_no_rating`<br>`tests/integration/test_spec001_repository_pins.py::test_spec001_exam_storage_writes_no_rating` |
| US6-AS5 | S1 | `tests/api/test_spec001_api.py::test_spec001_promoted_student_is_pending_and_keeps_history`<br>`tests/unit/application/test_spec001_rating_read_service.py::test_spec001_pending_diagnostic_and_history_courses`<br>`frontend/e2e/spec001-ratings.spec.ts › Estadísticas: diagnóstico pendiente y cursos de grados anteriores (US6-AS5/AS6)` |
| US6-AS6 | S1 | `tests/api/test_spec001_api.py::test_spec001_promoted_student_is_pending_and_keeps_history`<br>`tests/unit/application/test_spec001_rating_read_service.py::test_spec001_pending_diagnostic_and_history_courses` |
| US6-AS7 | S1 | `tests/api/test_spec001_api.py::test_spec001_group_ranking_basis_errors_and_pending`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_group_ranking_never_substitutes_another_rating`<br>`tests/unit/application/test_spec001_rating_read_service.py::test_spec001_group_ranking_on_the_group_course_without_substitution`<br>`frontend/e2e/spec001-ratings.spec.ts › Ranking del grupo: base, empates con el mismo puesto, valor tal cual y pendientes al final (US6-AS7/AS8)` |
| US6-AS8 | S1 | `tests/unit/domain/test_spec001_domain.py::test_spec001_rank_competition`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_rankings_follow_participation_and_competition`<br>`tests/unit/application/test_spec001_rating_read_service.py::test_spec001_competition_ranks_and_limit`<br>`frontend/e2e/spec001-ratings.spec.ts › Ranking del grupo: base, empates con el mismo puesto, valor tal cual y pendientes al final (US6-AS7/AS8)` |
| US6-AS9 | S1 | `tests/unit/domain/test_spec001_domain.py::test_spec001_rating_display_number_and_label_agree`<br>`tests/api/test_spec001_api.py::test_spec001_number_and_label_agree_on_every_surface`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_stored_precision_and_display_agree_on_both_engines`<br>`frontend/e2e/spec001-ratings.spec.ts › Número y rango salen del mismo valor: 999.6 → 1000 «Plata I» (US6-AS9)`<br>`frontend/e2e/spec001-ratings.spec.ts › La pantalla muestra display_rating tal cual, sin redondear por su cuenta (FR-028i/j)` |
| US7-AS1 | S1 | `tests/integration/test_spec001_catalogue.py::test_spec001_semillero_catalogue_by_grade`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_current_courses_are_the_catalogue`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_courses_of_a_grade_7_student` |
| US7-AS2 | S1 | `tests/integration/test_spec001_catalogue.py::test_spec001_register_user_rejects_semillero_without_a_valid_grade`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_api_registration_rejects_semillero_without_a_valid_grade` |
| US7-AS3 | S1 | `tests/integration/test_spec001_catalogue.py::test_spec001_enrol_only_in_the_catalogue` |
| US7-AS4 | INV | `tests/integration/test_spec001_catalogue.py::test_spec001_invitation_crosses_levels_without_changing_them` |
| US7-AS5 | INV | `tests/integration/test_spec001_invitations.py::test_spec001_a_gradeless_semillero_leaves_the_invitation_unused`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_gradeless_semillero_keeps_enrolments_but_no_new_invitation`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_gradeless_course_list_is_its_enrolments`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_current_courses_are_the_catalogue`<br>`frontend/e2e/f1-catalogue.spec.ts › Semillero sin grado: aviso, sin catálogo y con sus matrículas abiertas (FR-028o)` |
| US7-AS6 | S1 | `tests/integration/test_spec001_catalogue.py::test_spec001_course_list_marks_invited_courses`<br>`frontend/e2e/f1-catalogue.spec.ts › Un curso por invitación solo aparece en Mis matrículas (FR-028l)` |
| US8-AS1 | S1 | `tests/integration/test_spec001_practice_access.py::test_spec001_next_question_outside_enrolment_is_forbidden` |
| US8-AS2 | S1 | `tests/integration/test_spec001_practice_access.py::test_spec001_answer_outside_enrolment_changes_nothing` |
| US8-AS3 | S1 | `tests/integration/test_spec001_practice_access.py::test_spec001_diagnostic_outside_enrolment_is_forbidden` |
| US8-AS4 | S1 | `tests/integration/test_spec001_practice_access.py::test_spec001_enrolled_students_practise_as_before` |
| US8-AS5 | S1 | `tests/integration/test_spec001_practice_access.py::test_spec001_leaving_a_course_closes_it` |
| US9-AS1 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_regrade_moves_the_rating_by_the_difference_only`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_same_grade_again_moves_nothing` |
| US9-AS2 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_regrade_moves_the_rating_by_the_difference_only`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_higher_regrade_adds_the_difference` |
| US9-AS3 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_regrade_moves_the_rating_by_the_difference_only`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_lower_regrade_takes_back_the_difference` |
| US9-AS4 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_resubmission_returns_to_review_and_keeps_the_effect` |
| US9-AS5 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_retried_grading_returns_the_same_result_once`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_a_retried_grading_request_returns_the_same_body` |
| US9-AS6 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_two_simultaneous_gradings_apply_one_correction` |
| US9-AS7 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_floored_penalty_is_corrected_by_what_was_applied`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_the_floor_is_respected_and_the_applied_amount_counts` |
| US9-AS8 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_every_grading_is_kept_across_resubmissions`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_history_and_copies_are_for_the_groups_teacher_only` |
| US9-AS9 | B7 | `tests/integration/test_spec001_b7_api.py::test_spec001_b7_response_notification_and_list_report_the_amount_applied`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_a_floored_grade_reports_what_the_floor_let_through`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › la tarjeta muestra lo aplicado, no el delta calculado, y marca la copia`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › al calificar ve lo aplicado y envía la ronda de revisión; las copias aparecen marcadas` |
| US9-AS10 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_another_students_file_is_graded_zero_and_marked`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_upload_answers_copy_and_refusals`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › una copia queda calificada con 0 y lo dice` |
| US9-AS11 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_an_own_file_again_is_refused_and_changes_nothing`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_upload_answers_copy_and_refusals`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_own_file_for_another_item_is_refused`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › un archivo propio repetido se rechaza: «Este archivo pertenece a otro ejercicio.»` |
| US9-AS12 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_an_own_file_again_is_refused_and_changes_nothing`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_upload_answers_copy_and_refusals`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_own_file_for_the_same_item_is_refused`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › un archivo propio repetido se rechaza: «Ya subiste este archivo para este ejercicio.»` |
| US9-AS13 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_copy_counts_as_a_zero_and_differs_only_in_its_reason` |
| US9-AS14 | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_round_replaced_by_a_resubmission_is_refused_as_such`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_grading_a_round_the_student_replaced_answers_409`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › si el estudiante reenvió, el docente lo ve y la cola se recarga con el envío nuevo` |
| US9-AS15 | PM | `tests/integration/test_spec001_missing_item.py::test_spec001_an_exercise_not_in_the_bank_records_what_was_applied` |
| US10-AS1 | INV | `tests/integration/test_spec001_invitations.py::test_spec001_teacher_generates_single_use_invitations`<br>`tests/unit/domain/test_spec001_invitations.py::test_spec001_new_token_is_ten_characters_of_the_alphabet`<br>`tests/unit/domain/test_spec001_invitations.py::test_spec001_token_is_shown_in_two_groups_of_five`<br>`frontend/e2e/spec001-invitations.spec.ts › El docente genera invitaciones, ve sus estados, copia y anula (US10-AS1, FR-028t)` |
| US10-AS2 | INV | `tests/integration/test_spec001_invitations.py::test_spec001_redeeming_an_invitation_enrols_the_student`<br>`tests/unit/domain/test_spec001_invitations.py::test_spec001_redemption_input_is_normalised`<br>`frontend/e2e/spec001-invitations.spec.ts › El estudiante usa un código con o sin guion; uno ya usado muestra el aviso (US10-AS2, US10-AS3)` |
| US10-AS3 | INV | `tests/integration/test_spec001_invitations.py::test_spec001_a_used_invitation_is_refused`<br>`frontend/e2e/spec001-invitations.spec.ts › El estudiante usa un código con o sin guion; uno ya usado muestra el aviso (US10-AS2, US10-AS3)` |
| US10-AS4 | INV | `tests/integration/test_spec001_invitations.py::test_spec001_an_expired_invitation_is_refused` |
| US10-AS5 | INV | `tests/integration/test_spec001_invitations.py::test_spec001_a_revoked_invitation_is_refused`<br>`frontend/e2e/spec001-invitations.spec.ts › El docente genera invitaciones, ve sus estados, copia y anula (US10-AS1, FR-028t)` |
| US10-AS6 | INV | `tests/integration/test_spec001_invitations.py::test_spec001_the_old_reusable_code_no_longer_enrols` |
| US10-AS7 | INV | `tests/integration/test_spec001_invitations.py::test_spec001_simultaneous_redemptions_enrol_exactly_one` |
| US10-AS8 | INV | `tests/integration/test_spec001_invitations.py::test_spec001_a_gradeless_semillero_leaves_the_invitation_unused`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_gradeless_semillero_keeps_enrolments_but_no_new_invitation` |
| US10-AS9 | INV | `tests/integration/test_spec001_invitations.py::test_spec001_a_member_of_the_group_is_refused_without_consuming` |
| US10-AS10 | INV | `tests/integration/test_spec001_invitations.py::test_spec001_only_the_groups_teacher_manages_its_invitations`<br>`tests/api/test_teacher_resource_access.py::test_foreign_group_invitations_are_refused`<br>`tests/api/test_teacher.py::TestGroups::test_invitations_require_teacher_role`<br>`tests/integration/test_postgres_production_guards.py::test_postgres_permissions_diagnostic_and_canonical_answer` |
| US11-AS1 | TCH | `tests/integration/test_spec001_enrolment_teacher.py::test_spec001_a_group_without_a_course_enrols_with_its_teacher` |
| US11-AS2 | TCH | `tests/integration/test_spec001_enrolment_teacher.py::test_spec001_enrolment_without_the_groups_teacher_is_refused`<br>`tests/integration/test_spec001_enrolment_teacher.py::test_spec001_the_groups_own_course_enrols_from_the_catalogue` |
| US11-AS3 | TCH | `frontend/e2e/spec001-enrolment-teacher.spec.ts › Matricularme solo donde el docente del grupo revisa el curso; si no, la invitación (US11-AS3, FR-028w)` |
| US12-AS1 | GA | `tests/integration/test_spec001_ga_group_from_group.py::test_spec001_ga_the_students_of_a_group_join_another_and_keep_the_first`<br>`frontend/e2e/spec001-ga-group-from-group.spec.ts › la docente agrega los estudiantes de otro de sus grupos (US12-AS1, FR-028x)` |
| US12-AS2 | GA | `tests/integration/test_spec001_ga_group_from_group.py::test_spec001_ga_only_the_teachers_own_groups` |
| FR-001 | S1 | `tests/unit/domain/test_elo_model.py::TestExpectedScore::test_400_point_advantage_gives_approx_91_percent`<br>`tests/unit/domain/test_spec001_engine_pins.py::test_spec001_fr001_both_engine_paths_use_the_same_expected_success` |
| FR-002 | S1 | `tests/unit/domain/test_spec001_engine_pins.py::test_spec001_new_topic_answer_from_defaults`<br>`tests/unit/domain/test_spec001_domain.py::test_spec001_rating_delta` |
| FR-003 | S1 | `tests/unit/domain/test_spec001_engine_pins.py::test_spec001_rd_floor_30_holds_and_scales_the_change`<br>`tests/unit/domain/test_spec001_domain.py::test_spec001_next_rd_has_a_floor_of_30` |
| FR-004 | S1 | `tests/unit/domain/test_spec001_engine_pins.py::test_spec001_new_topic_answer_from_defaults`<br>`tests/unit/application/test_spec001_service.py::test_spec001_unrated_course_selects_at_1000_and_ignores_the_diagnostic_average`<br>`tests/api/test_student.py::test_first_practice_uses_diagnostic_rating` |
| FR-005 | S1 | `tests/unit/domain/test_spec001_domain.py::test_spec001_item_difficulty_delta` |
| FR-006 | S1 | `tests/unit/application/test_spec001_service_pins.py::test_spec001_uk_a_test_account_moves_only_its_own_rating` |
| FR-007 | S1 | `tests/integration/test_elo_single_source.py::test_an_invalid_attempt_does_not_move_the_rating`<br>`tests/integration/test_spec001_repository_pins.py::test_spec001_response_time_window_is_inclusive` |
| FR-008 | S1 | `tests/integration/test_spec001_repository_pins.py::test_spec001_response_time_window_is_inclusive`<br>`tests/integration/test_elo_single_source.py::test_an_invalid_attempt_does_not_move_the_rating`<br>`tests/unit/domain/test_spec001_domain.py::test_spec001_is_valid_response_time` |
| FR-008a | S1 | `tests/integration/test_spec001_course_topic_store.py::test_spec001_explicit_zero_seconds_is_invalid`<br>`tests/unit/domain/test_spec001_domain.py::test_spec001_is_valid_response_time`<br>`tests/unit/application/test_spec001_service.py::test_spec001_process_answer_reports_validity` |
| FR-009 | S1 | `tests/api/test_spec001_api.py::test_spec001_invalid_time_reports_and_records_no_change`<br>`tests/unit/application/test_spec001_service.py::test_spec001_process_answer_reports_validity` |
| FR-010 | S1 | `tests/integration/test_elo_single_source.py::test_concurrent_answers_on_the_same_item_compose_serially`<br>`tests/integration/test_spec001_concurrent_rating_writers.py::test_spec001_a_procedure_graded_during_an_answer_keeps_its_delta`<br>`tests/integration/test_spec001_concurrent_rating_writers.py::test_spec001_a_pvp_result_applied_during_an_answer_keeps_its_delta` |
| FR-011 | S1 | `tests/api/test_student.py::TestAnswer::test_ignores_tampered_item_data`<br>`tests/api/test_student.py::TestAnswer::test_invalid_answer_context_has_no_side_effects` |
| FR-012 | S1 | `tests/api/test_spec001_answer_pins.py::test_spec001_retry_with_the_same_key_returns_the_stored_result`<br>`tests/integration/test_postgres_production_guards.py::test_postgres_concurrent_answer_retry_has_one_effect` |
| FR-012a | S1 | `tests/integration/test_spec001_answer_retry.py::test_spec001_retry_returns_the_persisted_attempt_and_applies_once`<br>`tests/integration/test_spec001_answer_retry.py::test_spec001_boundary_values_are_a_real_boundary` |
| FR-013 | S1 | `tests/api/test_spec001_answer_pins.py::test_spec001_same_key_for_another_answer_is_a_conflict`<br>`tests/integration/test_postgres_production_guards.py::test_postgres_concurrent_answer_retry_has_one_effect` |
| FR-014 | UZ | `tests/api/test_spec001_answer_pins.py::test_spec001_exam_responses_never_carry_the_correct_option`<br>`tests/api/test_spec001_answer_pins.py::test_spec001_an_answer_returns_the_correct_option`<br>`tests/api/test_spec001_answer_pins.py::test_spec001_a_reserved_item_never_reveals_its_correct_option`<br>`frontend/e2e/practice-correct-answer.spec.ts › tras fallar, la práctica muestra la opción correcta y la del estudiante (FR-014)` |
| FR-015 | S1 | `tests/unit/application/test_spec001_service.py::test_spec001_badge_failure_is_logged_and_the_answer_returns` |
| FR-016 | S1 | `tests/unit/application/test_student_service.py::TestGetNextQuestion::test_variety_preserves_unseen_priority_and_session_exclusions`<br>`tests/unit/application/test_spec001_service_pins.py::test_spec001_failed_item_returns_after_three_questions`<br>`tests/unit/application/test_spec001_service_pins.py::test_spec001_item_correct_this_session_is_never_offered`<br>`tests/unit/application/test_student_service.py::TestTopicFilter::test_unknown_topic_filter_falls_back_to_full_pool` |
| FR-017 | S1 | `tests/unit/domain/test_spec001_engine_pins.py::test_spec001_selection_keeps_the_zdp_window_and_the_probability_band`<br>`tests/unit/domain/test_item_selector.py::test_spec001_band_widens_by_005_up_to_10_steps_then_whole_pool` |
| FR-018 | S1 | `tests/unit/domain/test_item_selector.py::TestControlledVariety::test_variety_stays_near_best_information_and_inside_zdp`<br>`tests/unit/domain/test_item_selector.py::TestFisherInformation::test_prefers_item_closest_to_50_percent_success` |
| FR-019 | S1 | `tests/unit/application/test_spec001_service_pins.py::test_spec001_exhausted_pool_mastery_threshold` |
| FR-020 | S1 | `tests/api/test_spec001_answer_pins.py::test_spec001_diagnostic_correct_at_1200_and_a_skipped_answer`<br>`tests/api/test_spec001_answer_pins.py::test_spec001_diagnostic_floor_is_760`<br>`tests/unit/domain/test_spec001_domain.py::test_spec001_diagnostic_tier`<br>`tests/unit/domain/test_spec001_domain.py::test_spec001_diagnostic_baseline` |
| FR-021 | S1 | `tests/integration/test_spec001_course_topic_store.py::test_spec001_diagnostic_writes_course_topic_baselines`<br>`tests/api/test_student.py::test_first_practice_uses_diagnostic_rating`<br>`tests/integration/test_postgres_production_guards.py::test_postgres_permissions_diagnostic_and_canonical_answer` |
| FR-020a | B5 | `tests/integration/test_spec001_diagnostic_result.py::test_spec001_first_diagnostic_is_all_initialized`<br>`tests/integration/test_spec001_diagnostic_result.py::test_spec001_retaken_diagnostic_keeps_a_practised_topic_mixed`<br>`tests/integration/test_spec001_diagnostic_result.py::test_spec001_returning_to_the_course_shows_the_current_rating`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — conservados e inicializados (US3-AS6) (FR-020a–c, FR-031a)` |
| FR-020b | B5 | `tests/integration/test_spec001_diagnostic_result.py::test_spec001_first_diagnostic_is_all_initialized`<br>`tests/integration/test_spec001_diagnostic_result.py::test_spec001_returning_to_the_course_shows_the_current_rating`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — conservados e inicializados (US3-AS6) (FR-020a–c, FR-031a)` |
| FR-020c | B5 | `tests/integration/test_spec001_diagnostic_result.py::test_spec001_first_diagnostic_is_all_initialized`<br>`tests/integration/test_spec001_diagnostic_result.py::test_spec001_retaken_diagnostic_keeps_a_practised_topic_mixed`<br>`tests/integration/test_spec001_diagnostic_result.py::test_spec001_retaken_diagnostic_with_every_topic_practised_keeps_all`<br>`tests/integration/test_spec001_diagnostic_result.py::test_spec001_a_result_stored_before_block_5_has_no_mark`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — todos inicializados (US3-AS5) (FR-020a–c, FR-031a)`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — conservados e inicializados (US3-AS6) (FR-020a–c, FR-031a)`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — todos conservados (US3-AS8) (FR-020a–c, FR-031a)` |
| FR-020d | DXE | `tests/integration/test_spec001_diagnostic_evidence.py::test_spec001_one_question_is_not_a_gap_nor_a_strength`<br>`tests/integration/test_spec001_diagnostic_evidence.py::test_spec001_two_questions_are_rated`<br>`tests/integration/test_spec001_diagnostic_evidence.py::test_spec001_a_stored_one_question_gap_is_shown_as_insufficient`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — conservados e inicializados (US3-AS6) (FR-020a–c, FR-031a)` |
| FR-022 | S1 | `tests/integration/test_spec001_repository_pins.py::test_spec001_validated_grade_adds_grade_minus_50_times_02`<br>`tests/integration/test_elo_single_source.py::test_a_validated_procedure_delta_is_applied_exactly_once`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_procedure_grade_bumps_the_items_course_topic_once` |
| FR-023 | S1 | `tests/integration/test_spec001_repository_pins.py::test_spec001_grade_out_of_range_changes_nothing`<br>`tests/api/test_procedure_grading.py::test_other_teacher_cannot_grade_or_view_submission`<br>`tests/api/test_procedure_grading.py::test_reassignment_between_lookup_and_update_prevents_grading` |
| FR-024 | S1 | `tests/integration/test_spec001_repository_pins.py::test_spec001_ai_proposed_score_changes_no_rating` |
| FR-024a | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_two_first_submissions_at_once_leave_one_procedure`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_the_unique_pair_index_waits_for_duplicates_to_be_merged` |
| FR-024b | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_regrade_moves_the_rating_by_the_difference_only`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_with_a_duplicate_pair_an_upload_changes_one_procedure`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_first_grading_is_todays_delta`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_same_grade_again_moves_nothing`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_higher_regrade_adds_the_difference`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_lower_regrade_takes_back_the_difference` |
| FR-024c | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_resubmission_returns_to_review_and_keeps_the_effect` |
| FR-024d | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_regrade_moves_the_rating_by_the_difference_only`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_floored_penalty_is_corrected_by_what_was_applied`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_the_floor_is_respected_and_the_applied_amount_counts`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_the_same_grade_after_a_floored_penalty_applies_the_remainder`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_a_regrade_below_zero_is_floored_again`<br>`tests/integration/test_spec001_concurrent_rating_writers.py::test_spec001_a_procedure_graded_during_an_answer_keeps_its_delta` |
| FR-024e | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_every_grading_is_kept_across_resubmissions`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_history_and_copies_are_for_the_groups_teacher_only` |
| FR-024f | B7 | `tests/integration/test_spec001_b7_api.py::test_spec001_b7_response_notification_and_list_report_the_amount_applied`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_the_teacher_export_reports_the_amount_applied`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_a_floored_grade_reports_what_the_floor_let_through`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › la tarjeta muestra lo aplicado, no el delta calculado, y marca la copia`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › al calificar ve lo aplicado y envía la ronda de revisión; las copias aparecen marcadas` |
| FR-024g | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_retried_grading_returns_the_same_result_once`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_two_simultaneous_gradings_apply_one_correction`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_stale_review_round_is_refused`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_a_retried_grading_request_returns_the_same_body` |
| FR-024h | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_installing_makes_every_earlier_grading_unknown_without_moving_a_rating`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_unknown_contribution_applies_nothing_and_stays_unknown`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_copy_counts_as_a_zero_and_differs_only_in_its_reason` |
| FR-024i | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_another_students_file_is_graded_zero_and_marked`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_an_ai_score_never_reopens_a_graded_procedure_or_a_copy`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_two_students_sending_one_new_file_leave_one_first_owner`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_upload_answers_copy_and_refusals`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_history_and_copies_are_for_the_groups_teacher_only`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_another_students_file_is_a_copy_for_any_item`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › una copia queda calificada con 0 y lo dice`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › al calificar ve lo aplicado y envía la ronda de revisión; las copias aparecen marcadas`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_copy_counts_as_a_zero_and_differs_only_in_its_reason` |
| FR-024j | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_an_own_file_again_is_refused_and_changes_nothing`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_upload_answers_copy_and_refusals`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_own_file_for_another_item_is_refused`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_reuploading_an_own_copy_is_refused_not_graded_again`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › un archivo propio repetido se rechaza: «Este archivo pertenece a otro ejercicio.»`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_file_refused_under_the_lock_is_not_left_behind`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_refused_upload_never_removes_a_file_in_use` |
| FR-024k | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_an_own_file_again_is_refused_and_changes_nothing`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_an_ai_score_never_reopens_a_graded_procedure_or_a_copy`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_upload_answers_copy_and_refusals`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_own_file_for_the_same_item_is_refused`<br>`tests/unit/domain/test_spec001_b7_procedures.py::test_spec001_b7_reuploading_an_own_copy_is_refused_not_graded_again`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › un archivo propio repetido se rechaza: «Ya subiste este archivo para este ejercicio.»`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_file_refused_under_the_lock_is_not_left_behind`<br>`tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_refused_upload_never_removes_a_file_in_use` |
| FR-024l | B7 | `tests/integration/test_spec001_b7_procedures.py::test_spec001_b7_a_round_replaced_by_a_resubmission_is_refused_as_such`<br>`tests/integration/test_spec001_b7_api.py::test_spec001_b7_grading_a_round_the_student_replaced_answers_409`<br>`frontend/e2e/spec001-b7-procedures.spec.ts › si el estudiante reenvió, el docente lo ve y la cola se recarga con el envío nuevo` |
| FR-024m | PM | `tests/integration/test_spec001_missing_item.py::test_spec001_an_exercise_not_in_the_bank_records_what_was_applied`<br>`tests/integration/test_spec001_missing_item.py::test_spec001_an_exercise_in_the_bank_is_recorded_as_applied` |
| FR-025 | S1 | `tests/unit/domain/test_spec001_domain.py::test_spec001_pvp_deltas`<br>`tests/unit/domain/test_spec001_engine_pins.py::test_spec001_pvp_equal_ratings_win_and_draw`<br>`tests/integration/test_pvp_repository.py::TestPvpStateSurvivesTheProcess::test_closing_a_match_twice_applies_the_delta_once`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_pvp_delta_reaches_every_rated_topic_once` |
| FR-026 | S1 | `tests/unit/application/test_spec001_service.py::test_spec001_pvp_lobby_rating_is_the_course_rating_read_outside_the_lock` |
| FR-027 | S1 | `tests/integration/test_pvp_repository.py::TestPvpStateSurvivesTheProcess::test_matches_orphaned_by_a_restart_are_closed`<br>`tests/integration/test_pvp_repository.py::TestPvpStateSurvivesTheProcess::test_a_live_match_is_left_alone`<br>`tests/integration/test_pvp_repository.py::TestPvpStateSurvivesTheProcess::test_spec001_abandonment_starts_after_600_seconds` |
| FR-028 | S1 | `tests/integration/test_spec001_course_topic_store.py::test_spec001_every_ranking_reads_the_canonical_rating`<br>`tests/api/test_spec001_api.py::test_spec001_every_surface_reads_the_canonical_rating`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_course_topic_ratings_are_new_table_rows_only` |
| FR-028a | S1 | `tests/unit/domain/test_spec001_domain.py::test_spec001_overall_rating`<br>`tests/unit/application/test_spec001_rating_read_service.py::test_spec001_overall_is_the_mean_of_course_ratings`<br>`tests/api/test_spec001_api.py::test_spec001_stats_overall_is_the_mean_of_current_courses`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_current_context_is_enrollments_in_the_users_catalogue` |
| FR-028b | S1 | `tests/api/test_spec001_api.py::test_spec001_promoted_student_is_pending_and_keeps_history`<br>`tests/unit/application/test_spec001_rating_read_service.py::test_spec001_pending_diagnostic_and_history_courses`<br>`tests/api/test_student.py::TestStats::test_stats_initial_elo`<br>`frontend/e2e/spec001-ratings.spec.ts › Estadísticas: diagnóstico pendiente y cursos de grados anteriores (US6-AS5/AS6)`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_pending_exam_snapshot_is_null_not_zero`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_genuine_zero_snapshot_is_reported_as_zero`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_diagnostic_after_the_exam_keeps_the_pending_snapshot`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_snapshot_recorded_before_the_status_is_unknown`<br>`tests/unit/application/test_teacher_service.py::TestGetStudentDashboard::test_pending_student_gets_no_number` |
| FR-028c | S1 | `tests/api/test_spec001_api.py::test_spec001_promoted_student_is_pending_and_keeps_history`<br>`tests/unit/application/test_spec001_rating_read_service.py::test_spec001_pending_diagnostic_and_history_courses` |
| FR-028d | S1 | `tests/api/test_spec001_api.py::test_spec001_group_ranking_basis_errors_and_pending`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_group_ranking_never_substitutes_another_rating`<br>`tests/unit/application/test_spec001_rating_read_service.py::test_spec001_group_basis_precedence` |
| FR-028e | S1 | `tests/integration/test_spec001_repository_pins.py::test_spec001_attempt_history_keeps_each_attempts_rating` |
| FR-028f | S1 | `tests/integration/test_spec001_course_topic_store.py::test_spec001_rankings_follow_participation_and_competition`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_global_participants_are_active_this_week`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_course_participants_count_only_that_course`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_group_and_weekly_participants`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_weekly_snapshot_stores_the_ranking_as_shown` |
| FR-028g | S1 | `tests/integration/test_spec001_repository_pins.py::test_spec001_weekly_snapshot_is_returned_unchanged`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_weekly_snapshot_stores_the_ranking_as_shown` |
| FR-028h | S1 | `tests/unit/domain/test_spec001_domain.py::test_spec001_rank_competition`<br>`tests/unit/application/test_spec001_rating_read_service.py::test_spec001_competition_ranks_and_limit`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_rankings_follow_participation_and_competition` |
| FR-028i | S1 | `tests/unit/domain/test_spec001_domain.py::test_spec001_round_for_display_is_half_up`<br>`tests/unit/domain/test_spec001_domain.py::test_spec001_average_then_round_once`<br>`tests/unit/application/test_spec001_rating_read_service.py::test_spec001_full_precision_until_the_one_rounding`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_stored_precision_and_display_agree_on_both_engines`<br>`tests/integration/test_spec001_answer_retry.py::test_spec001_retry_returns_the_persisted_attempt_and_applies_once`<br>`frontend/e2e/spec001-ratings.spec.ts › La pantalla muestra display_rating tal cual, sin redondear por su cuenta (FR-028i/j)` |
| FR-028j | S1 | `tests/unit/domain/test_spec001_domain.py::test_spec001_rating_display_number_and_label_agree`<br>`tests/api/test_spec001_api.py::test_spec001_number_and_label_agree_on_every_surface`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_stored_precision_and_display_agree_on_both_engines`<br>`frontend/e2e/spec001-ratings.spec.ts › Número y rango salen del mismo valor: 999.6 → 1000 «Plata I» (US6-AS9)`<br>`frontend/e2e/spec001-ratings.spec.ts › Panel docente usa display_rating y rank_label de la API (US6-AS3, FR-028j)`<br>`tests/unit/interface/test_spec001_v1_compat.py::test_spec001_v1_number_and_rank_come_from_one_display_value`<br>`tests/unit/interface/test_spec001_v1_compat.py::test_spec001_v1_views_rank_only_through_the_display_value` |
| FR-028k | S1 | `tests/unit/domain/test_spec001_catalogue.py::test_spec001_semillero_catalogue_is_the_courses_of_the_grade`<br>`tests/unit/domain/test_spec001_catalogue.py::test_spec001_semillero_without_a_grade_has_no_course`<br>`tests/unit/domain/test_spec001_catalogue.py::test_spec001_other_levels_are_their_block`<br>`tests/unit/domain/test_spec001_catalogue.py::test_spec001_unknown_level_falls_back_to_universidad`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_semillero_catalogue_by_grade`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_current_courses_are_the_catalogue` |
| FR-028l | INV | `tests/integration/test_spec001_catalogue.py::test_spec001_invitation_crosses_levels_without_changing_them`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_gradeless_semillero_keeps_enrolments_but_no_new_invitation`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_course_list_marks_invited_courses`<br>`frontend/e2e/f1-catalogue.spec.ts › Un curso por invitación solo aparece en Mis matrículas (FR-028l)`<br>`tests/integration/test_spec001_invitations.py::test_spec001_redeeming_an_invitation_enrols_the_student`<br>`tests/integration/test_enrol_joins_no_group.py::test_an_invitation_still_joins_the_group` |
| FR-028m | S1 | `tests/unit/domain/test_spec001_catalogue.py::test_spec001_valid_semillero_grades_are_6_to_11`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_register_user_rejects_semillero_without_a_valid_grade`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_api_registration_rejects_semillero_without_a_valid_grade`<br>`tests/integration/test_spec001_catalogue.py::test_spec001_enrol_only_in_the_catalogue` |
| FR-028n | S1 | `tests/integration/test_spec001_course_block_constraint.py::test_spec001_new_database_accepts_exactly_the_four_blocks`<br>`tests/integration/test_spec001_course_block_constraint.py::test_spec001_constraint_with_extra_values_is_left_as_it_is`<br>`tests/integration/test_spec001_course_block_constraint.py::test_spec001_old_database_stops_the_migration`<br>`tests/integration/test_spec001_course_block_constraint.py::test_spec001_migrate_py_exits_1_on_an_old_database` |
| FR-028o | S1 | `tests/integration/test_spec001_catalogue.py::test_spec001_gradeless_course_list_is_its_enrolments`<br>`frontend/e2e/f1-catalogue.spec.ts › Semillero sin grado: aviso, sin catálogo y con sus matrículas abiertas (FR-028o)`<br>`frontend/e2e/f1-catalogue.spec.ts › Semillero con grado: sin aviso (FR-028o)` |
| FR-028p | INV | `tests/unit/domain/test_spec001_invitations.py::test_spec001_token_alphabet_has_no_lookalike_characters`<br>`tests/unit/domain/test_spec001_invitations.py::test_spec001_new_token_is_ten_characters_of_the_alphabet`<br>`tests/unit/domain/test_spec001_invitations.py::test_spec001_new_token_draws_each_character_with_the_given_choice`<br>`tests/unit/domain/test_spec001_invitations.py::test_spec001_token_is_shown_in_two_groups_of_five`<br>`tests/unit/domain/test_spec001_invitations.py::test_spec001_between_one_and_fifty_invitations_at_once`<br>`tests/unit/domain/test_spec001_invitations.py::test_spec001_invitation_count_must_be_a_whole_number`<br>`tests/integration/test_spec001_invitations.py::test_spec001_teacher_generates_single_use_invitations`<br>`tests/integration/test_spec001_invitations.py::test_spec001_one_to_fifty_invitations_at_once`<br>`tests/integration/test_spec001_invitations.py::test_spec001_a_token_collision_is_drawn_again`<br>`tests/integration/test_spec001_invitations.py::test_spec001_only_the_groups_teacher_manages_its_invitations`<br>`tests/api/test_teacher.py::TestGroups::test_generate_list_and_revoke_invitations`<br>`tests/api/test_teacher.py::TestGroups::test_invitation_count_is_validated`<br>`frontend/e2e/teacher-load-errors.spec.ts › grupos: si no se pueden generar invitaciones, se dice` |
| FR-028q | INV | `tests/unit/domain/test_spec001_invitations.py::test_spec001_redemption_input_is_normalised`<br>`tests/unit/domain/test_spec001_invitations.py::test_spec001_empty_input_normalises_to_nothing`<br>`tests/unit/domain/test_spec001_invitations.py::test_spec001_redemption_refusal`<br>`tests/integration/test_spec001_invitations.py::test_spec001_redeeming_an_invitation_enrols_the_student`<br>`tests/integration/test_spec001_invitations.py::test_spec001_simultaneous_redemptions_enrol_exactly_one`<br>`tests/integration/test_spec001_invitations.py::test_spec001_one_student_redeeming_two_invitations_at_once_uses_one`<br>`tests/integration/test_spec001_invitations.py::test_spec001_repository_redemption_statuses`<br>`frontend/e2e/spec001-invitations.spec.ts › El estudiante usa un código con o sin guion; uno ya usado muestra el aviso (US10-AS2, US10-AS3)` |
| FR-028r | INV | `tests/unit/domain/test_spec001_invitations.py::test_spec001_redemption_refusal`<br>`tests/integration/test_spec001_invitations.py::test_spec001_a_used_invitation_is_refused`<br>`tests/integration/test_spec001_invitations.py::test_spec001_an_expired_invitation_is_refused`<br>`tests/integration/test_spec001_invitations.py::test_spec001_a_revoked_invitation_is_refused`<br>`tests/integration/test_spec001_invitations.py::test_spec001_repository_redemption_statuses`<br>`frontend/e2e/spec001-invitations.spec.ts › El estudiante usa un código con o sin guion; uno ya usado muestra el aviso (US10-AS2, US10-AS3)` |
| FR-028s | INV | `tests/unit/domain/test_spec001_invitations.py::test_spec001_redemption_refusal`<br>`tests/integration/test_spec001_invitations.py::test_spec001_a_gradeless_semillero_leaves_the_invitation_unused`<br>`tests/integration/test_spec001_invitations.py::test_spec001_a_member_of_the_group_is_refused_without_consuming`<br>`tests/integration/test_spec001_invitations.py::test_spec001_a_group_without_course_is_refused_without_consuming`<br>`tests/integration/test_spec001_invitations.py::test_spec001_only_a_student_redeems_an_invitation`<br>`tests/integration/test_spec001_invitations.py::test_spec001_one_student_redeeming_two_invitations_at_once_uses_one`<br>`tests/integration/test_spec001_invitations.py::test_spec001_repository_redemption_statuses` |
| FR-028t | INV | `tests/unit/domain/test_spec001_invitations.py::test_spec001_invitation_status`<br>`tests/integration/test_spec001_invitations.py::test_spec001_teacher_generates_single_use_invitations`<br>`tests/integration/test_spec001_invitations.py::test_spec001_the_teacher_sees_the_public_name_of_who_used_it`<br>`tests/integration/test_spec001_invitations.py::test_spec001_a_revoked_invitation_is_refused`<br>`tests/integration/test_spec001_invitations.py::test_spec001_an_expired_invitation_is_refused`<br>`tests/integration/test_spec001_invitations.py::test_spec001_only_the_groups_teacher_manages_its_invitations`<br>`tests/api/test_teacher.py::TestGroups::test_generate_list_and_revoke_invitations`<br>`tests/api/test_teacher_resource_access.py::test_foreign_group_invitations_are_refused`<br>`frontend/e2e/spec001-invitations.spec.ts › El docente genera invitaciones, ve sus estados, copia y anula (US10-AS1, FR-028t)`<br>`frontend/e2e/teacher-load-errors.spec.ts › grupos: si las invitaciones no cargan, no se muestran como «Aún no hay invitaciones»` |
| FR-028u | INV | `tests/integration/test_spec001_invitations.py::test_spec001_the_old_reusable_code_no_longer_enrols`<br>`tests/integration/test_spec001_invitations.py::test_spec001_invitations_are_an_additive_migration`<br>`tests/api/test_teacher.py::TestGroups::test_groups_carry_no_reusable_code` |
| FR-028v | TCH | `tests/unit/domain/test_spec001_catalogue.py::test_spec001_catalogue_enrolment_needs_the_groups_teacher`<br>`tests/integration/test_spec001_enrolment_teacher.py::test_spec001_a_group_without_a_course_enrols_with_its_teacher`<br>`tests/integration/test_spec001_enrolment_teacher.py::test_spec001_enrolment_without_the_groups_teacher_is_refused`<br>`tests/integration/test_spec001_enrolment_teacher.py::test_spec001_the_groups_own_course_enrols_from_the_catalogue`<br>`tests/integration/test_spec001_enrolment_teacher.py::test_spec001_a_course_already_enrolled_keeps_its_group`<br>`tests/integration/test_enrol_joins_no_group.py::test_catalogue_enrolment_ignores_a_group_id` |
| FR-028w | TCH | `tests/integration/test_spec001_enrolment_teacher.py::test_spec001_the_course_list_says_which_courses_enrol`<br>`frontend/e2e/spec001-enrolment-teacher.spec.ts › Matricularme solo donde el docente del grupo revisa el curso; si no, la invitación (US11-AS3, FR-028w)`<br>`frontend/e2e/spec001-enrolment-teacher.spec.ts › Una matrícula rechazada muestra el mensaje del servidor (FR-028w)` |
| FR-028x | GA | `tests/integration/test_spec001_ga_group_from_group.py::test_spec001_ga_the_students_of_a_group_join_another_and_keep_the_first`<br>`tests/integration/test_spec001_ga_group_from_group.py::test_spec001_ga_only_the_teachers_own_groups`<br>`frontend/e2e/spec001-ga-group-from-group.spec.ts › la docente agrega los estudiantes de otro de sus grupos (US12-AS1, FR-028x)` |
| FR-029 | S1 | `tests/integration/test_spec001_course_topic_store.py::test_spec001_answer_writes_only_the_items_course_topic`<br>`tests/unit/interface/test_spec001_v1_compat.py::test_spec001_v1_answer_lands_on_the_items_course_and_topic`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_diagnostic_writes_course_topic_baselines`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_procedure_grade_bumps_the_items_course_topic_once` |
| FR-029a | S1 | `tests/unit/application/test_spec001_service.py::test_spec001_selection_rating_is_topic_or_course`<br>`tests/unit/application/test_spec001_service.py::test_spec001_unrated_course_selects_at_1000_and_ignores_the_diagnostic_average`<br>`tests/unit/application/test_spec001_rating_read_service.py::test_spec001_course_rating_of`<br>`tests/unit/application/test_spec001_service.py::test_spec001_pvp_shows_pending_never_the_1000_fallback`<br>`tests/api/test_spec001_api.py::test_spec001_course_map_shows_unrated_topics_as_pending` |
| FR-029b | S1 | `tests/integration/test_spec001_course_topic_store.py::test_spec001_pvp_delta_reaches_every_rated_topic_once`<br>`tests/integration/test_spec001_concurrent_rating_writers.py::test_spec001_a_pvp_result_applied_during_an_answer_keeps_its_delta` |
| FR-029c | S1 | `tests/integration/test_spec001_course_topic_store.py::test_spec001_pvp_player_without_rated_topics_gets_zero`<br>`tests/unit/infrastructure/test_pvp_logic.py::test_spec001_game_end_sends_the_applied_delta_and_reason`<br>`tests/unit/infrastructure/test_pvp_logic.py::test_spec001_game_end_reports_not_applied_when_persistence_fails` |
| FR-030 | S1 | `tests/api/test_spec001_api.py::test_spec001_preview_equals_the_applied_change`<br>`frontend/e2e/spec001-ratings.spec.ts › Práctica muestra la previsión que envía la API (US6-AS2)`<br>`tests/unit/interface/test_spec001_v1_compat.py::test_spec001_v1_stakes_preview_is_the_applied_change` |
| FR-031 | S1 | `tests/unit/domain/test_spec001_domain.py::test_spec001_one_rank_scale`<br>`tests/api/test_spec001_api.py::test_spec001_meta_ranks_is_public_and_ascending`<br>`frontend/e2e/spec001-ratings.spec.ts › Inicio lista los rangos de /api/meta/ranks`<br>`tests/api/test_spec001_api.py::test_spec001_meta_ranks_is_cacheable` |
| FR-031a | B5 | `tests/integration/test_spec001_diagnostic_result.py::test_spec001_first_diagnostic_is_all_initialized`<br>`tests/integration/test_spec001_diagnostic_result.py::test_spec001_retaken_diagnostic_keeps_a_practised_topic_mixed`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — todos inicializados (US3-AS5) (FR-020a–c, FR-031a)`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — conservados e inicializados (US3-AS6) (FR-020a–c, FR-031a)`<br>`frontend/e2e/spec001-ratings.spec.ts › Diagnóstico: una sola cifra, la vigente, y el mensaje del resultado — todos conservados (US3-AS8) (FR-020a–c, FR-031a)` |
| FR-032 | S1 | `tests/api/test_spec001_answer_pins.py::test_spec001_exam_submission_changes_no_rating`<br>`tests/integration/test_spec001_repository_pins.py::test_spec001_exam_storage_writes_no_rating` |
| FR-033 | S1 | `tests/integration/test_spec001_reconciliation.py::test_spec001_existing_rows_and_unassigned_legacy_rows_are_left_alone` |
| FR-034 | S1 | `tests/integration/test_spec001_reconciliation.py::test_spec001_topic_label_row_reaches_only_the_practised_course`<br>`tests/integration/test_spec001_reconciliation.py::test_spec001_course_name_equal_to_a_topic_label`<br>`tests/integration/test_spec001_reconciliation.py::test_spec001_diagnostic_makes_the_courses_topics_eligible`<br>`tests/integration/test_spec001_reconciliation.py::test_spec001_course_row_most_recent_wins_and_is_never_summed` |
| FR-034a | S1 | `tests/integration/test_spec001_reconciliation.py::test_spec001_topic_label_row_reaches_only_the_practised_course`<br>`tests/integration/test_spec001_reconciliation.py::test_spec001_course_row_most_recent_wins_and_is_never_summed`<br>`tests/api/test_spec001_api.py::test_spec001_stats_marks_approximate_baselines`<br>`tests/unit/application/test_teacher_service.py::TestGetStudentDashboard::test_rated_student_gets_the_derived_rating_and_its_label`<br>`frontend/e2e/spec001-ratings.spec.ts › Estadísticas marcan las líneas base aproximadas de la reconciliación (FR-034a)`<br>`tests/unit/interface/test_spec001_v1_compat.py::test_spec001_v1_teacher_topic_table_marks_approximate_baselines`<br>`tests/api/test_spec001_api.py::test_spec001_course_map_marks_approximate_topics`<br>`frontend/e2e/spec001-ratings.spec.ts › Mapa y riel del curso marcan los temas con línea base aproximada (FR-034a)` |
| FR-034b | S1 | `tests/integration/test_spec001_reconciliation.py::test_spec001_existing_rows_and_unassigned_legacy_rows_are_left_alone` |
| FR-035 | S1 | `tests/integration/test_spec001_reconciliation.py::test_spec001_course_row_most_recent_wins_and_is_never_summed` |
| FR-036 | S1 | `tests/integration/test_spec001_reconciliation.py::test_spec001_reconciliation_is_idempotent`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_every_ranking_reads_the_canonical_rating`<br>`tests/api/test_spec001_api.py::test_spec001_every_surface_reads_the_canonical_rating`<br>`tests/integration/test_spec001_course_topic_store.py::test_spec001_course_topic_ratings_are_new_table_rows_only` |
| FR-037 | S1 | `tests/integration/test_spec001_practice_access.py::test_spec001_next_question_outside_enrolment_is_forbidden`<br>`tests/integration/test_spec001_practice_access.py::test_spec001_diagnostic_outside_enrolment_is_forbidden`<br>`tests/integration/test_spec001_practice_access.py::test_spec001_enrolled_students_practise_as_before`<br>`tests/integration/test_spec001_practice_access.py::test_spec001_leaving_a_course_closes_it`<br>`tests/integration/test_spec001_practice_access.py::test_spec001_ensure_enrolled` |
| FR-037a | S1 | `tests/integration/test_spec001_practice_access.py::test_spec001_answer_outside_enrolment_changes_nothing`<br>`tests/integration/test_spec001_practice_access.py::test_spec001_diagnostic_outside_enrolment_is_forbidden`<br>`tests/integration/test_spec001_practice_access.py::test_spec001_leaving_a_course_closes_it`<br>`tests/integration/test_spec001_practice_access.py::test_spec001_ensure_enrolled` |

## Appendix — As-is evidence

Brownfield exception to "no implementation detail": where the current behaviour lives, so each
`[AS-IS]` claim can be checked (constitution agent rule 5). Not part of the requirements.

| FR | Evidence |
|---|---|
| FR-001–003 | `src/domain/elo/uncertainty.py:27-44`, `src/domain/elo/vector_elo.py` |
| FR-004 | `src/domain/elo/vector_elo.py` defaults; `api/dependencies.py:198-203` (diagnostic seed) |
| FR-005–006 | `src/application/services/student_service.py:158-162` (item RD passed through unchanged; until delivery UK) |
| FR-007–008 | `sqlite_repository.py:1294-1401`, `postgres_repository.py:1648-1700` |
| FR-008a | `save_answer_transaction` in both repositories: `attempt_data.get("time_taken", 30.0) or 30.0` reads 0 as absent; `api/schemas/student.py:57` accepts `time_taken` with `ge=0` |
| FR-009 | `api/routers/student.py:225-238` reports `elo_after − elo_before` from compute |
| FR-010 | `save_answer_transaction` (BEGIN IMMEDIATE / FOR UPDATE users→items); `tests/integration/test_elo_single_source.py` |
| FR-011, FR-014 | `api/routers/student.py:155-175`; V2-R9 |
| FR-012–013 | `api/routers/student.py:176-200` |
| FR-012a | `api/routers/student.py` `replay()` rounds the stored `attempts.elo_after` (PostgreSQL `REAL`); the first response rounds `cog_data["elo_after"]` (full precision) — from 1181 at difficulty 1000: 1189.344952 → 1189.34 first; PostgreSQL returns the stored value as 1189.345 → 1189.35 on retry |
| FR-015 | `student_service.py:203-213` (`except Exception: pass`) |
| FR-016, FR-019 | `student_service.py:66-98` |
| FR-017–018 | `src/domain/selector/item_selector.py:40-80` |
| FR-020–021 | `api/routers/student.py:954-960, 1007-1053` |
| FR-020a–c | `api/routers/student.py:996` (a stored result is returned as saved), `:1060` (FR-021 check), `:1071` (each topic carries the diagnostic's value), `:1076` (`initial_elo` = mean of those values); `frontend/src/pages/Student/CourseEntry.tsx:210-211` («ELO INICIAL», rounded in the browser), `:237` |
| FR-022–024 | `procedure_elo_delta` in `src/domain/elo/model.py`; `validate_procedure_submission` (both repos) |
| FR-025, FR-027 | `api/websocket/pvp.py:28, 83-125`; `finish_pvp_match`, `expire_stale_pvp_matches` |
| FR-026 | `api/websocket/pvp.py:191` (global `current_elo`) vs `finish_pvp_match` (course key) |
| FR-028 | `get_latest_elo_by_topic`, `_refresh_global_elo` (both repos); `aggregate_global_elo` |
| FR-028d | `get_group_ranking` (both repos) ← `api/routers/student.py:401-413` (unvalidated `course_id`), `api/routers/teacher.py:328-337` (no course); `groups.course_id` nullable |
| FR-028e | `get_latest_attempts`, `get_student_attempts_detail`, `export_teacher_student_data` |
| FR-028f | `get_global_ranking`, `get_course_ranking`, `get_weekly_ranking`, `get_student_rank` (both repos) ← `student_view.py:538, 610, 634, 729, 757`, `teacher_view.py:465, 495, 528` |
| FR-028h | `ORDER BY elo DESC` / `ORDER BY ue.global_elo DESC` with no tie-break in every ranking query (both repos) |
| FR-028i | PostgreSQL rating columns are `REAL` (4-byte: `999.4999999::real` = 999.5); `round(..., 2)` (half-to-even) in API responses; `Math.round` on every rating in `Stats.tsx:142, 199, 229`, `RankBadge.tsx:52`, teacher `fmtMiles` |
| FR-028j | label from full precision: `api/routers/student.py:287` (`_elo_to_rank(global_elo)`), `Teacher/Dashboard.tsx:137, 207, 400` (`rankFor(s.global_elo)`); number rounded on screen: `Stats.tsx:142`, `RankBadge.tsx:52` |
| FR-028k | `get_available_courses_by_level` (both repos) filters on block `Semillero {grade}°`, which no course has; without a grade it returns every `Semillero` course; `student_view.py` `_student_block` (V1) |
| FR-028l | `enroll_by_code` (`api/routers/student.py:311`) reads `group["id"]` while `get_group_by_invite_code` returns `group_id` (500 on both engines), and has no grade check; `GET /api/student/courses` returns only `get_available_courses` |
| FR-028m | `api/schemas/auth.py:22` (`grade` optional for every level); `POST /api/student/enroll` checks only that the course exists |
| FR-028v | `StudentService.enroll_from_catalogue` (`src/application/services/student_service.py`) calls `enroll_user(user_id, course_id)` with no group; `_procedure_reaches_teacher` (both repositories) links a procedure to a teacher only through a group with no course or with the item's course |
| FR-028w | `CourseResponse` (`api/schemas/student.py`) has no field for it; `Courses.tsx` offers «Matricularme» for every catalogue course and its enrol mutation has no `onError` |
| FR-028n | `_migrate_courses_block_check`: `postgres_repository.py:1228` (returns only if the definition contains `'Semillero 6'`, so it drops and re-adds every run), `sqlite_repository.py:915` (probe insert, then rename → create → copy → drop) |
| FR-028o | `frontend/src/pages/Student/Courses.tsx` shows `courses.noAvailable` for an empty catalogue |
| FR-028p, FR-028u | Before delivery INV: `generate_group_invite_code` (both repositories) wrote one random 6-character code to `groups.invite_code`, replacing the previous one; `POST /api/teacher/groups/{id}/invite-code`; `GET /api/teacher/groups` returned `invite_code` |
| FR-028q | Before delivery INV: `enroll_by_code` (`api/routers/student.py`) looked the group up with `get_group_by_invite_code` and enrolled any number of students with the same code |
| FR-028g | `weekly_rankings` table; `save_weekly_ranking`, `get_ranking_history` ← `teacher_view.py:550, 556` |
| FR-029 | `student_view.py:385`, `api/routers/student.py:166`, `useStudentSession.ts:74`, `finish_pvp_match`, `validate_procedure_submission`, diagnostic submit |
| FR-030 | `frontend/src/pages/Student/Practice.tsx:27-33` |
| FR-031 | `api/routers/student.py:1497` (`_RANK_THRESHOLDS`), `src/interface/streamlit/state.py:31`, `frontend/src/pages/Teacher/Dashboard.tsx:20`, `Teacher/Groups.tsx:14`, `Home.tsx:36`, `api/routers/student.py:963` (`_DIAG_LEAGUES`) |
| FR-032 | `api/routers/student.py` exam submit ("examen no afecta ELO") |
| FR-037, FR-037a | `api/routers/student.py` `next_question`, `answer`, `diagnostic_status`, `diagnostic_submit`: no enrolment check (only PvP checks it, `api/websocket/pvp.py`) |
