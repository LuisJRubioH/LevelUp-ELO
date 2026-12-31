# Feature Specification: Item Bank

**Feature Branch**: `008-item-bank` (one branch per delivery once implementation starts)

**Created**: 2026-10-20

**Status**: Draft for the owner's approval. Written from the as-is survey
(`docs/sdd/item-bank-survey.md`, LuisJRubioH/LevelUp-ELO#50), re-verified on 2026-10-19 (its § 7),
with the owner's decisions of 2026-10-20 (its § 8, D1 … D6). Delivery A pins what already holds:
the fixes B7, B13, B15, B20, B21 and B22 merged on 2026-10-20 (#108, #110, #111, #113, #116,
#117, #118). B19 (topics too fine) was decided in a third round: a coarse topic carries the
rating, the fine label becomes a subtopic.

**Input**: Roadmap M8 (`docs/sdd/roadmap.md`): the item bank — its validation, its sync into both
databases, the course catalogue, and the life of an item.

**Outcome served** (constitution VIII): a student is served only items that are well formed, of a
difficulty that means what the bank says, in the course and topic their rating is kept for — and a
wrong item can be taken out of circulation without losing anyone's history.

## Code Scope *(mandatory)*

- `scripts/validate_bank.py` — the bank validator CI runs
- `scripts/build_epa8_bank.py` — the EPA8 bank generator and its `--check`
- `scripts/build_olympiad_bank.py` — the olympiad banks' generator and its `--check` (delivery O)
- `src/domain/bank/olympiad.py` — the olympiad courses: grades, the Colegio courses each takes
  and the topics a course lends, ids, names and how a grade's bank is composed (deliveries O, O11)
- `scripts/update_id_manifest.py` — appends new ids to the id manifest (delivery V)
- `src/domain/bank/rules.py` — the bank's rules, read by the validator and the EPA8 generator
  (delivery V)
- `items/id_manifest.json` — each id's course and topic (delivery V; outside the bank fingerprint)
- `items/bank/` — the bank files (content is data; their rules are this spec's)
- `src/domain/bank/catalogue.py` — the course catalogue: block and name of every course, the
  semillero rule (delivery C)
- `src/domain/entities.py` — `in_catalogue` reads the catalogue's semillero grade (delivery C;
  shared with spec 001)
- `scripts/db_sync_check.py` — section 2: neither repository holds a course map (delivery C;
  shared with spec 002)
- `src/infrastructure/persistence/sqlite_repository.py`,
  `src/infrastructure/persistence/postgres_repository.py` — the bank sync, which reads the course
  catalogue, item reads (shared with specs 001, 002, 006)
- `src/infrastructure/persistence/schema_version.py` — the bank fingerprint (shared with spec 002)
- `src/infrastructure/ml/calibration.py` — the display calibrator
- `src/domain/bank/recalibration.py` — the bank sync's difficulty rule and the recalibration
  plan (delivery L)
- `scripts/recalibrate_items.py` — the audited recalibration script (delivery L)
- `scripts/repairs/retire_orphan_items.py` — retires the items no bank file carries (delivery L)
- `src/domain/selector/item_selector.py` — which items practice can serve (shared with spec 001)
- `api/routers/teacher.py`, `api/routers/student.py` — the template paths that ask for reserved
  items (delivery R; shared with spec 006)
- `src/application/interfaces/repositories.py` — the item read's signature (delivery R; shared)
- `.github/workflows/ci.yml` — the «Banco de preguntas» job (shared)
- `src/domain/bank/item_import.py` — reading the committee's file of unseen questions (delivery IM)
- `api/routers/item_import.py` — the admin's import, the imported questions and their images
  (delivery IM)
- `frontend/src/pages/Admin/Items.tsx` — the admin's «Preguntas inéditas» screen (delivery IM)
- `src/domain/bank/own_items.py` — what a teacher's own question lacks and what is refused, and
  how an option names its image (deliveries MB, MC)
- `api/routers/own_items.py` — the teacher's bank (deliveries MB, MC)
- `api/item_images.py` — a question's image as the API keeps it (deliveries IM, MB)
- `frontend/src/pages/Teacher/MyItems.tsx`, `frontend/src/pages/Teacher/MyItemEditor.tsx`,
  `frontend/src/pages/Teacher/ImageAdjuster.tsx`, `frontend/src/pages/Teacher/LatexField.tsx`,
  `frontend/src/pages/Teacher/latexKeys.ts` — «Mis preguntas», its editor and the image's cut
  (delivery MB)
- `frontend/src/components/Math/latex.ts` — how a text is split into prose and formulas, and what
  keeps a formula from being drawn (delivery MB)
- `frontend/src/components/Question/ExamQuestion.tsx` — an exam's question as the student sees it,
  shared by the exam and the editor (delivery MB; shared with spec 006)
- `frontend/src/components/Question/optionText.ts`,
  `frontend/src/components/Question/OptionImage.tsx` — an option that is an image (delivery MC)
- `scripts/draft_olympiad_items.py` — drafts of questions for the committee from the extracted
  textbook statements (delivery BR)
- `items/drafts/olimpiada_8/` — the drafts it wrote, waiting for the committee's review (delivery
  BR; outside `items/bank/`, so neither the sync, the validator nor the manifest reads them)
- `src/domain/bank/saber11.py` — the course «Saber 11 — Matemáticas»: the Icfes categories and
  subtopics, ids, tags and how its bank is composed (delivery S11)
- `scripts/build_saber11_bank.py` — the Saber 11 bank's generator and its `--check` (delivery S11)
- `src/domain/bank/mapa_10_11.py` — the closed lists of the 10.° and 11.° map (deliveries RG, PC)
- `src/domain/bank/fichas.py` — a content card of the 10.° and 11.° map: its format and checks
  (delivery FC)
- `api/fichas.py` — reads the cards of `Implementacion/fichas_10_11/` once per process (delivery FC)
- `frontend/src/components/Ficha/` — a card as the student reads it, and «Repasa la ficha» in
  practice (delivery FC)
- `frontend/src/pages/Student/Ficha.tsx` — a card's own screen, opened from the course map
  (delivery FC)
- `frontend/src/pages/Student/Leccion.tsx` — an entry lesson's own screen, opened from the course
  map (delivery LE)
- `src/domain/bank/ruta_10_11.py` — the route of the 10.° and 11.° map: its steps, read from
  `Implementacion/MAPA_CONTENIDO_10_11.md` § 3, and each step's state (delivery RM)
- `api/ruta.py` — reads the map's route once per process (delivery RM)
- `src/application/services/student_service.py` — practice of a route step does not serve its last
  answers again (delivery VE)
- `frontend/src/pages/Student/CourseMap.tsx`, `frontend/src/pages/Student/RouteMap.tsx` — the
  trail of the 10.° and 11.° courses, by unit, and a step's sheet (delivery RM; shared with
  spec 003)
- `frontend/src/pages/Student/RouteStepBar.tsx`, `frontend/src/pages/Student/routeStep.ts` — the
  route step inside the practice screen (delivery UC)
- `frontend/src/pages/Student/UnitScene.tsx`, `frontend/src/pages/Student/sceneImages.ts`,
  `frontend/src/pages/Student/unitImages.ts` — a unit's scene, its pictures and the covers of the
  route's courses and units (deliveries EU and PU)
- `frontend/src/pages/Student/UnitPortal.tsx`, `frontend/src/pages/Student/unitPortals.ts` — the
  story of a unit of the route (deliveries HN, HP and HE)
- `api/routers/teacher.py` (`student_route`, `group_route`), `api/schemas/teacher.py`
  (`StudentRouteResponse`, `GroupRouteResponse`) — the teacher reads a student's and a group's
  route (delivery PD; the router is spec 006's)
- `frontend/src/pages/Teacher/Dashboard.tsx` (`StudentRouteSection`),
  `frontend/src/pages/Teacher/Groups.tsx` (`GroupRouteSection`) — where the teacher sees them
  (delivery PD; the screens are spec 006's)
- `src/domain/bank/precalculo.py` — the 11.° course «Precálculo y cálculo»: its sources, ids,
  tags and how its bank is composed (delivery PC)
- `scripts/build_precalculo_bank.py` — the 11.° course's generator and its `--check` (delivery PC)
- `src/domain/bank/nuevos_10_11.py` — the builder's new 10.° and 11.° questions: their checks,
  ids, tags and images (deliveries PC, TG)
- `src/domain/bank/trigonometria.py` — how the 10.° course's bank is composed (delivery TG)
- `src/domain/bank/olympiad_practice.py` — the olympiad's practice questions of encargo 04: their
  closed lists, checks, ids and images (delivery OP)
- `scripts/build_trigonometria_bank.py` — the 10.° course's generator and its `--check` (delivery
  TG)
- `src/domain/bank/semillero_10_11.py` — the Semillero courses of 10.° and 11.°: their closed topic
  lists, the new questions' checks, ids and goals, and how a bank is composed (delivery SM)
- `scripts/build_semillero_bank.py` — the Semillero 10.° and 11.° generator and its `--check`
  (delivery SM)
- `src/domain/bank/estadistica.py` — the two statistics courses: the map ids, the copies and how
  a bank is composed (delivery ES)
- `scripts/build_estadistica_bank.py` — the statistics generator and its `--check` (delivery ES)
- `items/source/mapa_10_11/trigonometria_base.json` — the 10.° course's items from before TG, where
  a correction to one of them is made (delivery TG)
- `items/topic_regroups.json` — the recorded regroups, the one exception to FR-011 (delivery RG)
- `src/domain/elo/regrouping.py` — what the ratings of a regrouped topic become (deliveries T, RG)
- `scripts/repairs/split_topic_ratings.py` — splits the ratings of a regrouped topic (delivery RG)
- `src/domain/bank/pensamiento.py` — the thinking each topic is read as (deliveries RG, PC; owned
  by spec 006 IF)

## Deliveries *(this spec is delivered in steps)*

Constitution 1.1.0, § Governance: `PENDING` is allowed only in rows of an open delivery; the pull
request that completes a delivery marks it closed and fills all its rows.

| Delivery | Content | State |
|---|---|---|
| **UY** | Signing in, signing up and the lessons with the design rules (the team's teacher, 2026-12-28: «Sigue trabajando en cosas pendientes», the screens the student app's design round left out): one accent (the brand's violet, no turquoise), the small grey text at 4.5:1, one type scale, line icons in place of emojis, 44 px controls and button text without arrows. The lessons' five zone colours keep their code | closed |
| **UX** | The student app with the design rules (the team's teacher, 2026-12-27: «Preparar la ronda», after the measured review with her course's frontend-design skill): one accent (the brand's violet), the small grey text at 4.5:1, one type scale, line icons in the navigation, 44 px targets and button text without arrows | closed |
| **UR** | The route as in the sketch (the team's teacher, 2026-12-27: «Pasarlo al código», after approving the Claude Design sketch drawn from a course platform she recorded): the travelled stretch in solid brand violet and the rest dotted, «Continuar mi ruta» kept at the bottom, an index of the units always in view, the step's sheet beside the map on a wide screen, and KatIA's simplified cat on the button that opens her chat. Course cards with route progress wait on the courses list carrying that progress | closed |
| **UE** | The route and lessons in class (the team's teacher, 2026-12-26: «ataquemos el funcionamiento», the working part of the screens inventory before class, its look left for the redesign): the route scrolls to the current step, a locked step says what opens it and «back» leaves the map for the courses; a lesson that could not be marked read says so and stays | closed |
| **UC** | The screens before class (the team's teacher, 2026-12-23: «Todos», approving the screens review before Oulad is used in class from 2027-01-18): practising a route step names the step, its answers and how it is completed, leads back to the route without closing the session and, when the step is done, says so and offers the next open step; a reload keeps the practice; with a course open the phone's bottom bar carries «Mapa»; entering a route course with its diagnostic done opens the route | closed |
| **A** | As-is pins: the validator's checks, the bank content tests, a failed sync releasing the database, duplicate ids resolved alike on both engines, a map change resyncing, the calibrator loaded once, the retired repository methods staying gone | closed |
| **T** | Topics and subtopics (B19): the coarse topic carries the rating, the fine label becomes `subtopic` (additive `items.subtopic` column, both engines, `SCHEMA_VERSION` bump); DIAN and EPA8 regrouped once; a warning for a topic with fewer than 5 items. Lands **before** V commits the id manifest | closed |
| **V** | Validator rules: an integer difficulty in 400–2000 (D1), no existing id changing course or topic against a committed id manifest (D4), the EPA8 bank checked against its generator in CI (D6) | closed |
| **C** | One course catalogue: block and name of every course in one module that both repositories and the validator read; semillero block and grade from the file name (D5) | closed |
| **L** | An item's life: `"retired": true` takes an item out of practice, exams and PvP without deleting it (D2); a difficulty edited in the bank wins over the calibrated one, an untouched one keeps it, and an audited recalibration script (D3). Additive migrations on both engines and a `SCHEMA_VERSION` bump (AGENTS § Database) | closed |
| **R** | Items reserved for templates (2027 municipal olympiad): `"reserved": true` keeps an item out of practice, the diagnostic, standard exams, PvP, the map and the block counts, and serves it only through a teacher's template; additive `items.reserved_at` (both engines, `SCHEMA_VERSION` 10); the validator requires a boolean | closed |
| **O** | Olympiad courses, one per grade (2027 municipal olympiad): «Olimpiada 6.°» … «Olimpiada 11.°» in the Semillero block, each in the catalogue of the semillero students of its grade; its bank the Semillero items of its grade and the Colegio courses of its MEN grade group, copied under their own ids by a generator CI checks byte for byte; its own unseen questions added from `items/source/olimpiada/` | closed |
| **BR** | Drafts of questions for the committee: three wrong options — each one named error — proposed for the extracted grade-8 textbook statements that have one checkable answer, written in the import format of IM, one file per book and unit, every question marked «borrador»; the import refuses a question with that mark, so no draft is stored before the committee reviews it | closed |
| **S11** | The course «Saber 11 — Matemáticas» (block Colegio): its questions gathered in `items/source/saber11/` with the Icfes category, subtopic, competence and context, checked against the framework's closed lists and written to the bank by a generator CI checks byte for byte; ids from the question itself, so a batch can be reordered; a question with a doubt waits outside the bank. The catalogue names the course once its first batch is in (60 questions, 2026-12-09) | closed |
| **RG** | The 10.° course regrouped into the six topics of its map (owner, 2026-12-08/09): its 104 items and their 208 olympiad copies change topic once, in place, with a subtopic from the map's closed lists; the change is recorded in `items/topic_regroups.json`, the one exception to FR-011, and the CI accepts exactly it; the ratings on «Trigonometría» are copied to each new topic by a repair and the old rows archived; the course is renamed «Trigonometría y Geometría Analítica» | closed |
| **PC** | The 11.° Colegio course «Precálculo y cálculo» (owner, 2026-12-09, D3): its bank written by a generator CI checks byte for byte, from the `calculo_diferencial` items the builder assigned to 11.° — copied under their own ids with the map's topic and subtopic, so `calculo_diferencial` stays a Universidad course — and the new 11.° questions of encargo 03, with an id from the question itself; every item on the 11.° map's closed lists | closed |
| **O11** | Olimpiada 11.° takes from «Precálculo y cálculo» its topics «Números reales y desigualdades» and «Funciones» — limits and derivatives stay for the school year (owner, 2026-12-08); a Colegio course can lend an olympiad grade only some of its topics | closed |
| **TG** | The 10.° course's bank written by a generator CI checks byte for byte: its items from before, kept verbatim as its base, then the builder's new 10.° questions of encargo 03 — 20 oblique triangles and 40 of analytic geometry and conics, each key reviewed by the planner — with an id from the question itself and their figures as WebP; Olimpiada 10.° and 11.° copy them | closed |
| **OP** | The olympiad's own practice questions (encargo 04: number theory, counting and probability, geometry, algebra and functions, logic) enter Olimpiada 10.° and 11.° through the olympiad generator, batch by batch, each key reviewed by the planner: not reserved, with an id from the question itself, on the encargo's closed lists, a question with a doubt waiting outside; both grades complete: in each, 25 questions each of number theory, counting and probability, geometry, and algebra and functions, and 15 of logic | closed |
| **RC** | The content map's first cycle (MAPA_CONTENIDO_10_11.md § 4–5): rate of change in 10.° and 11.° — new questions for the four empty subtopics «modelación de fenómenos periódicos» and «razón de cambio» (10.°), «tasa media e instantánea» and «gráfica a partir de la derivada» (11.°), each reaching its map goal with at least two items of difficulty ≥ 1100 and at most half of the new ones routine; written by the planner, every key checked by computation; no change to a generator | closed |
| **EL** | The content map's second cycle: two of 11.°'s empty subtopics, «exponencial y logarítmica» (C11.F5) and «sucesiones y aproximación» (C11.L1) — new questions reaching each map goal with at least three items of difficulty ≥ 1100 and at most half routine; written by the planner, every key checked by computation; no change to a generator (Olimpiada 11.° copies the «Funciones» ones, O11) | closed |
| **PE** | The content map's third cycle: 11.°'s last empty subtopics of priority 1, «coordenadas polares» (C11.F6) and «error y precisión» (C11.L2) — new questions reaching each map goal with at least three items of difficulty ≥ 1100 and at most half routine — and one new item of difficulty ≥ 1100 in each inherited subtopic of «Funciones» and «Límites y continuidad» that had none; written by the planner, every key checked by computation; no change to a generator (Olimpiada 11.° copies the «Funciones» ones, O11) | closed |
| **FC** | The content cards of the 10.° and 11.° map (`Implementacion/fichas_10_11/`: short explanation, worked example, typical error of one subtopic) reach the student: the course map lists each topic's cards, a card opens in a screen of its own, and a practice item answered wrong offers its subtopic's card; read from the files, checked against the map's closed lists, never storing anything | closed |
| **LE** | The map's two entry lessons without a rating (C11.R0, repaso de expresiones algebraicas; C11.L0, exploración de lo infinitesimal; map assumption [S6]) reach the student through FC's path: written in the cards' folder with «Va en» in place of «Para practicar», listed first among their topic's cards on the course map and opened in a screen of their own; no rating, no practice notice, no new subtopic | closed |
| **RM** | The 10.° and 11.° courses walk the content map's route on the trail, as 8.° walks its lessons (owner, 2026-12-10): one step per subtopic and entry lesson in the order of `MAPA_CONTENIDO_10_11.md` § 3, a banner per unit, nothing locked, a subtopic step done with 5 answers and 70 % right and a lesson step once marked read; a subtopic step opens a sheet whose practice narrows to its subtopic; read from the map, never stored | closed |
| **SM** | The twelve Semillero courses of 10.° and 11.° (one per subject, 1–4 items each) filled: at least 12 new questions per course written by the planner on closed topic lists of two coarse topics per course, in the map's template (demand, named errors, solution), every key checked by computation; the hand-written items kept first and as written, the new ones a generator's output with id `SEM<g>-<hash>` that CI checks byte for byte; Olimpiada 10.° and 11.° copy them; nothing of the olympiad's own practice (OP) | closed |
| **EN** | Every topic of the 10.° and 11.° maps opens with an entry lesson (owner, 2026-12-11: «escribir las lecciones de 10.° y 11.°»): nine more lessons in LE's format — six of 10.° and three of 11.° (Funciones, La derivada, Aplicaciones de la derivada) — each an «Apartado» row of `MAPA_CONTENIDO_10_11.md` § 3 right before its topic's first subtopic; text only, no code change | closed |
| **IM** | The olympiad's unseen questions imported by the admin from the committee's JSON file and images, without a change to the repository: each in the olympiad course of its grade, reserved; reviewed before anything is stored; stored in one transaction, the same file twice storing nothing; additive `items.imported_at`, `items.imported_by` and `imported_item_images` (both engines, `SCHEMA_VERSION` 18) | closed |
| **MB** | A teacher's own question bank (the team's teacher, 2026-12-29, for a colleague testing the teacher console: «poder subir preguntas de manera individual utilizando latex para poner las fórmulas matemáticas y cargar imágenes y con eso montar un banco propio», for «cada materia que tenga a cargo»; after approving the sketch, «Pasarlo al código»): «Mis preguntas» in the console, private to its teacher, by the courses of their groups; an editor with LaTeX buttons, an image cut in the browser and the student's own view beside it; an incomplete question kept as a draft; the exam form draws on Oulad's bank and on theirs; additive `items.owner_id`, `own_draft`, `own_correct_index`, `image_alt` and `image_size` (both engines, `SCHEMA_VERSION` 21) | closed |
| **MC** | Images in the options of a teacher's own questions (in the sketch the team's teacher approved, 2026-12-29): each option is a text or an image, put, cut and described as the statement's; it is stored inside the option's own text, so the exam, its grading, its results and its printed sheet need no other change; no schema change | closed |
| **MD** | A teacher deletes a question of theirs that students have already met (the team's teacher, 2026-12-29: «Agregar el botón»): it leaves their bank and every new exam; the exams already started keep it and their results; no schema change | closed |
| **ES** | Two Colegio courses, «Estadística 10.°» and «Estadística 11.°», on the closed lists of `Implementacion/MAPA_ESTADISTICA_10_11.md` (8 topics, 29 subtopics): 107 items of `saber11_matematicas` and `probabilidad` copied under `ES<g>-<source id>` (the sources keep theirs) and 132 new questions written by the planner in the map's template, every numeric key checked by computation; both banks a generator's output that CI checks byte for byte; one demand tag per item, at most half routine per subtopic; one ficha per subtopic; the trail walks the statistics map's route | closed |
| **EE** | Every topic of the two statistics courses opens with an entry lesson too (owner, 2026-12-11, through the coordinator: the statistics lessons, as EN wrote 10.° and 11.°'s): eight lessons in LE's format — E10.M0, C0, D0, P0 and E11.E0, T0, P0, R0 — each an «Apartado» row of `MAPA_ESTADISTICA_10_11.md` § 3 right before its topic's first subtopic; FR-102 extended to both courses; text and one test only, no code change | closed |
| **LI** | Every entry lesson of 10.° and 11.° (map and statistics) carries a slot for KatIA's picture at its head (owner, 2026-12-11: «¿dejaste los espacios para las imágenes de KatIA?»): a lesson may hold a picture line, read as an image block; the API leaves out a picture whose WebP is not in `frontend/public/` yet; nine new prompts for the map's new lessons, the statistics lessons reuse their unit's image | closed |
| **SO** | Geometría Semillero 10.° and 11.° carry the oblique triangles and the conics (owner, 2026-12-13: «agrega las preguntas al semillero y al grado»; the grade course and both olympiads already had them): every unreserved item of «Triángulos oblicuángulos» and «Geometría analítica y cónicas» of `trigonometria` copied under `SEM<g>-<source id>` by the Semillero generator, the source keeping its own; Olimpiada 10.° and 11.° skip these copies, since they already copy the source | closed |
| **EU** | Each unit of the 10.° and 11.° route opens as the student walks it, as 8.°'s scenes do (owner, 2026-12-18: «se bloquean como en 8.°»): within a unit a step opens when the one before it is done, the first step of every unit is open, a step done before stays done; the API refuses a locked step; the unit's banner opens its scene, one card per step with its picture (the entry lesson's KatIA, the subtopic's drawing of encargos 15–16), a locked card grey with a lock | closed |
| **PU** | The covers of the 10.° and 11.° route (owner, 2026-12-19: «Portadas de 10.° y 11.°», then «Ponerlas en la app»): the KatIA pictures the builder drew on 2026-12-11 and 12 for each course and unit of Trigonometry and Precalculus, never published, come in as WebP; a route course's map opens with its cover (the two statistics courses share theirs) and each unit's scene opens with its unit's picture | closed |
| **HN** | The story of the 10.° and 11.° route, first Trigonometry (owner, 2026-12-19: asked whether 10.° and 11.° tell a story like 8.°'s Álgebra, asked for the proposal «de acuerdo a las temáticas … de cada escenario», approved the pilot of unit 1, «el guion»; 2026-12-20: «Seguimos» for the rest of the course): a unit's scene opens with its story — welcome, the scene with the unit's guide and KatIA's question, three «Antes de entrar» questions checked on the spot and never stored — and closes with it once every step is done; Trigonometry's four units have theirs, and its six entry lessons tell their scene through KatIA and the guides, keeping their history | closed |
| **HP** | The story of Precálculo y cálculo (owner, 2026-12-20: «Seguir con Precálculo», after HN's Trigonometry): the course's four units have their story on HN's portal — the thread «dos escritorios, una curva» from the owner's proposal, with Tobías, Hanna, Martha and Lotte as guides — and its five entry lessons tell their scene through KatIA and the guides, keeping their history; C11.R0, which had no scene, gets one | closed |
| **HE** | The story of both statistics courses (owner, 2026-12-20: «sigue», after HP): the eight units of Estadística 10.° and 11.° have their story on HN's portal — the thread «la casa de los registros» from the owner's proposal, with Sam, Clara, Félix, Bruno, Agnes, Pip, Otto and Rosa as guides — each unit's scene opens with its KatIA picture, and the eight entry lessons tell their scene through KatIA and the guides, keeping their history | closed |
| **VE** | Short steps of the 10.° and 11.° route stop holding a student back (owner, 2026-12-23, choosing «Las dos» for the steps with 7 questions or fewer, before using Oulad in class on 2027-01-18): a subtopic step is also completed with 4 right answers in any 5 consecutive valid answers to it, whatever the share of all of them, and practice of a step whose items the student has all seen serves none of its last answers to it, up to three; the bank's new questions for these steps come in a later delivery | closed |
| **VP** | The bank's new questions for the short steps of the 10.° and 11.° route (owner, 2026-12-23: «Las dos», then «aprobadas las preguntas» after reviewing them): 96 new questions written by the planner, 4 for each of the 24 steps that held 7 or fewer — 64 of Trigonometría, 32 of Precálculo y cálculo — one per demand where the step allows it, every numeric key checked by computation; they enter through FR-077 and FR-072 with no change to a generator, and the olympiads and Geometría Semillero copy them as they copy the rest; every subtopic step of both courses now holds at least 8 live questions | closed |
| **PD** | The teacher sees the 10.° and 11.° route (owner, 2026-12-23: «Sí, prepáralo», after the first-day guides found the teacher's console shows no step of the route for Trigonometría or Precálculo y cálculo): the student's panel lists their steps by unit with each one's state and right answers, and how many are done; a group's panel shows where the group is — how many students are on each step and did it — and each student's steps done and current step, those behind first; the sheet of a step states both ways it is completed (FR-128, FR-094) | closed |
| **CX** | Extras of Precálculo y cálculo that other schools' 11.° teach and the map left thin (owner, 2026-12-23: «Escríbelas» to the coverage review that found the map covers the school's four periods and the MEN DBA of 11.°, then «Todo aprobado» after reviewing them): 26 new questions written by the planner — 10 on one-sided and trigonometric limits, 5 on implicit differentiation, 5 on higher-order derivatives, 6 on spherical coordinates — on the map's closed lists, every key checked by computation; and four cards (C11.L3, D3, D4, F6) that explain them; no new subtopic and no change to a generator | closed |
| **DE** | The entry diagnostic of 10.° and 11.° (owner, 2026-12-24: «Las 3», then «Apruebo todas» after reviewing the 24 questions in a sheet, with «cuidado con cortar los =» and «alinear … con respecto al =»): what a student brings from the grade before, 12 questions per course in four «Entrada» areas, three each, every key checked by computation; they are items reserved for a teacher's template (FR-035), so the teacher gives them through «Exámenes» as a practice test, one copy per group, and reads each group's results by question, area and student; the course's map, route, practice and ratings do not change | closed |
| **VA** | The practice and courses screens as in the sketch (the team's teacher, 2026-12-28: after a design critique of entrada, Mis cursos, ruta and práctica she chose «mostremos la respuesta correcta antes de pasar a la siguiente», asked to see the fixes before any code — «solo con descripcion verbal no es suficiente» — and, after approving the sketch, said «Pasarlo al código»; the correct option itself is spec 001 UZ): the route step bar is one compact row, a route course in «Materias» has one main button, the question card holds only its statement, and a missed answer's card names the correct option in a calm tone, with «Siguiente pregunta» first and «¿Por qué? Pregúntale a KatIA» below; the topic's rating stays as it was | closed |
| **VB** | The route on the phone as in the sketch (the team's teacher, 2026-12-28: after a design critique of entrada, Mis cursos, ruta and práctica she asked «con los cambios que teniamos pendientes, pódemos ir adelantando?», saw a sketch of the entry and route fixes drawn with her course's rule of avoiding redundant texts, and said «Pasarlo al código»): the course bar stays at the top with the course and its progress, «Continuar mi ruta» is the route's main button over a fading band and the map leaves room at its end, and a locked step no longer repeats under its label what opens it: a tap says which step opens it | closed |
| **VC** | The route's main button opens the current step (the team's teacher, 2026-12-29, on her phone: «El botón de comenzar mi ruta no funciona»; the route already opens at the current step (FR-143), so a button that only scrolled there changed nothing on the screen, above all on a student's first step): «Continuar mi ruta» takes the student to the current step and opens it as a tap on it does | closed |
| **VD** | The route opens on the next step (the team's teacher, 2026-12-29: a colleague tried «Precálculo y cálculo» on his phone and saw no content beyond the main nodes; 25 of its 29 steps start locked and nothing said what each held; her words, «si no es lo suficientemente intuitivo para un adulto, ahora imagina para un chico de 15 años»; she saw the sketch and chose «Pasarlo al código»): «Tu siguiente paso» with one button on top, what comes next in the unit and what opens it, the unit's cards in a sheet, and a locked lesson that says so | closed |
| **VF** | Entry lessons open with three questions and read in parts (the team's teacher, 2026-12-29: the sketch of the 11.° route she chose to build, «Pasarlo al código», puts a short first question before the long reading; she approved the 33 questions for «Trigonometría y Geometría Analítica» and «Precálculo y cálculo» with «Quedan así»): three questions first, one at a time and with the options in another order on each attempt; all three right may skip the reading; the reading one stop at a time | closed |

## Clarifications

### Session 2026-10-20 (owner decisions, survey § 8)

- Q: Difficulty range (B6)? → A: an integer in 400–2000, as an error; AGENTS corrected; the 32 easy
  semillero items are not re-rated (D1).
- Q: Retiring an item (B8)? → A: `"retired": true` in the bank JSON; never a DELETE (D2).
- Q: A difficulty edited in the bank (B9)? → A: the edit wins; an untouched value keeps the
  calibration; an audited D\* recalibration script (D3).
- Q: Moving an item to another course or topic (B10)? → A: forbidden; a moved item gets a new id
  and the old one is retired (D4).
- Q: The course maps (B14)? → A: one shared catalogue module; every course named explicitly (D5).
- Q: EPA8 (B23)? → A: `build_epa8_bank.py --check` in the bank job (D6).
- Q: Topics too fine (B19)? → A: deferred at first; decided in the third round below.

### Session 2026-10-20, second round (owner decisions on the draft)

- Q: Where does the id manifest live (N1)? → A: `items/id_manifest.json`, outside `items/bank/`,
  so the sync never reads it as a course (FR-011).
- Q: What does «audited» mean (N2)? → A: every recalibration change is recorded in an additive
  database table on both engines, not a log file, so the record survives deploys (FR-032).
- Q: Can a retired item come back (N3)? → A: yes, by removing the mark; it stays bound to its
  course and topic through the manifest (FR-033).

### Session 2026-10-20, third round (B19)

- Q: DIAN has 293 items in 209 topics and EPA8 60 in 59, so most topics carry one item and a
  rating that one answer sets. What carries the rating? → A: the coarse topic (EPA8: the five
  «Pensamiento …» areas; DIAN: «Constitución Política» and its peers); the fine label is kept as a
  subtopic for study reports — «it was a writing problem» (owner). FR-040 … FR-043.
- Q: What happens to ratings already stored on the old fine topics? → **To confirm in the plan**
  (Assumptions): recommended, each student's fine-topic ratings of one coarse topic are combined
  into it as their mean, marked `approximate` with provenance, never rebuilt from attempts.

### Session 2026-11-25 (delivery R)

- Q: The olympiad's tests use questions no student has seen, or questions of the open bank every
  student can practise? → A: unseen ones (user, 2026-11-25: «Inéditas»). The same bank holds them,
  marked `"reserved": true`: kept out of every serving path but a teacher's template.
- Who may see reserved items is the console's question (spec 006 and the read-only accounts the
  user chose for the other institutions' teachers, 2026-11-25); R serves them to any teacher who
  builds a template, as every bank item is today.

### Session 2026-12-01 (delivery O)

- Q: How is each grade's olympiad test built, when the olympiad mixes subjects that Oulad keeps as
  separate courses? → A: one olympiad course per grade (user, 2026-11-25: «Opción 1 pero con
  detalle»): its lessons are Colegio's, and its bank mixes the Colegio and Semillero banks.
- Q: Which Colegio material goes into each grade, beside the Semillero bank of the grade? → A: by
  the MEN grade groups (user, 2026-12-01): 6.º–7.º Aritmética básica; 8.º Álgebra básica and
  Evaluar para Avanzar 8.°; 9.º Álgebra básica; 10.º–11.º Trigonometría and Álgebra básica.
  Geometría (3 items) waits until it has a practice's worth.
- Where the courses live: only a semillero student carries a grade (spec 004), so each course is in
  the Semillero block with grade g, and spec 001 FR-028k's catalogue of grade g includes it. Its
  participants are imported as semillero with the form's grade (spec 009).
- An item id never changes course (FR-011), so a course cannot hold another course's items: each is
  a copy with its own id, `OLI<g>-<source id>`, written by a generator — as EPA8's bank is (FR-012).
  A copy calibrates on its own; ratings are the olympiad course's (spec 001).
- The lessons with the same progress as Álgebra básica are spec 003 delivery OL (spec 003 FR-066).

### Session 2026-12-03 (delivery IM)

- Q: Who adds the committee's roughly 800 unseen questions, if a change to the repository needs a
  developer? → A: the admin, from the platform (user, 2026-12-03: «sigue con la importación de
  preguntas inéditas»).
- Q: In what format does the committee hand them? → A: a JSON file (user, 2026-12-03: «JSON»).
- Q: How does the committee state a question's difficulty? → A: as a number on the platform's
  scale, an integer in 400–2000, as the bank's rule says (user, 2026-12-03: «Número ELO 400–2000»;
  FR-010).
- Q: Can a question carry a figure? → A: yes, optional: an image file sent with the JSON and named
  by the question (user, 2026-12-03).
- The imported questions live only in the database, not in `items/bank/`: the bank sync never
  touches them (it reads only the bank files' ids), the id manifest does not record them, and the
  orphan repair (FR-034) leaves them alone. An imported question's id comes from its grade,
  statement and options (`OLI<g>-IN-<hash>`), so it cannot collide with a generated copy
  (`OLI<g>-<source id>`) nor change course (FR-011's meaning).

### Session 2026-12-06 (delivery BR)

- Q: The committee writes about 800 unseen questions from nothing; can the textbook extraction
  help? → A: yes: propose the wrong options for the statements already extracted, which carry an
  answer and a difficulty, in the import format, for the committee to review instead of writing
  from nothing (user, the olympiad plan: «Borradores de preguntas»).
- Which statements: those whose answer is one and can be checked — a number, an equation with one
  solution, an expression (Implementacion/CABOS_SUELTOS.md D4: «un distractor bueno no es un número
  al azar, es el resultado de cometer un error concreto»). Each wrong option is one named error
  applied once to the computation or to the answer, so the committee judges the error, not a
  number.
- A draft is not an unseen question: it comes from a textbook students may own. Every file and
  every question says so, and the committee changes the data of the ones the test needs unseen.
- The import refuses a question still marked «borrador»: the only way a draft reaches the database
  is a person removing the mark after reading it.

### Session 2026-12-08 (delivery S11)

- Q: Preparation for the Saber 11 test? → A: start now, alongside the year's topics; a course
  «Saber 11 — Matemáticas» in the Colegio block, for students to train on their own and teachers to
  build mock tests; topics the three categories of the Icfes framework, subtopics its contents
  (Marco de referencia Saber 11, table 1), competence and context as tags; open for practice, not
  reserved (owner; Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md § 6).
- The questions are gathered by hand (the builder, Implementacion/encargos/ENCARGO_02); the planner
  writes the generator. An id is derived from the topic, statement and options, as IM's, so a batch
  can be split or reordered without moving an id; the topic is in the key because an id never
  changes topic (FR-011). A question whose key or subtopic its author doubts carries `duda` and
  waits outside the bank: nobody but the planner decides it.

### Session 2026-12-09 (delivery RG)

- Q: How do the 103 items of «Trigonometría» reach the topics of the 10.° map? → A: their topic
  changes in place, once, from a reviewed list, recorded beside the manifest; not new ids with the
  old ones retired, which would silently shrink every template that uses them, the olympiad's
  included, and restart each item's uncertainty (owner, approving
  Implementacion/DECISIONES_REAGRUPACION_10_11.md D1 A). The rule FR-011 stays for everything
  else; a new regroup is a new amendment.
- Q: The ratings students already have on «Trigonometría»? → A: copied to each of the six new
  topics as an approximate starting point with its provenance; the old row archived (D2 A). The
  course rating does not move the day of the change.
- Q: The course's name? → A: «Trigonometría y Geometría Analítica» (same id), since conics are in
  it (D3). The 11.° course is «Precálculo y cálculo» (its own delivery).
- Q: How is it delivered? → A: one pull request per task (owner, 2026-12-09); RG is one.
- The list is the builder's assignment (encargo 01, `items/source/mapa_10_11/asignacion_existentes.json`),
  reviewed by the planner (Implementacion/encargos/REVISION_ENTREGA_1.md); trig104, which
  replaced trig92, takes trig92's place.

### Session 2026-12-09 (delivery PC)

- Q: The 11.° course? → A: a new Colegio course «Precálculo y cálculo», apart from
  `calculo_diferencial`, which keeps its university items (owner, approving
  Implementacion/DECISIONES_REAGRUPACION_10_11.md D3 without the «Matemáticas 11.° —» prefix).
  Its five topics and closed subtopics are the 11.° map's (MALLAS § 5).
- The `calculo_diferencial` items reach it as copies under `PC11-<id>`, as the olympiad's do
  (FR-011: an id never changes course), with the topic and subtopic of the builder's assignment
  (encargo 01) and the planner's two changes (REVISION_ENTREGA_1: q29, q86). The 19 items the
  assignment leaves at university level are not copied.
- The new questions (encargo 03, `items/source/mapa_10_11/nuevos/`) of grade 11 enter with an id
  from their topic, statement and options, as S11's; their demand becomes a readable tag; the
  solution, the named errors and the source stay in the source. A question with `duda` waits, as
  in S11. The planner reviews every key before a batch enters (30 reviewed, 2026-12-09).
- The olympiad 11.° adding the course's two first topics is its own pull request (owner,
  2026-12-08: one pull request per task).

### Session 2026-12-09 (delivery O11)

- Q: What does Olimpiada 11.° take from the 11.° course? → A: only «Números reales y
  desigualdades» and «Funciones»; limits and derivatives are for the school year (owner,
  2026-12-08, Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md § 5). Olimpiada 10.° takes nothing
  from it. The copies are the olympiad's as always (`OLI11-<id>`), so the topics a course lends are
  a table beside the Colegio courses, not a filter in the generator.

### Session 2026-12-09 (delivery TG)

- The builder's second delivery completes encargo 03: 20 oblique-triangle and 40 conic questions
  with 12 figures, the original checkers passing. The planner reviewed every key and figure (none
  wrong). The one doubt (conicas_02 #7) was about the encargo's own example — its distractor «6 m»
  does not come from taking the denominators as semi-axes, which gives 4√65 — so the question
  enters as written and the example is corrected (Implementacion/encargos/REVISION_ENTREGA_2.md).
- How do they reach `trigonometria`, a bank edited by hand? → its items move verbatim to a base
  file and the bank becomes a generator's output, as S11's and PC's, so a later batch needs no hand
  edit; ids `TG10-` and a hash, as PC's. The base is where a correction to an old item is made.
- A `duda` that is null or empty is no doubt (the builder's checker writes `null` once a doubt is
  resolved).

### Session 2026-12-09 (delivery OP)

- Where do encargo 04's practice questions go? → in the olympiad course of their grade, not in the
  Semillero banks (planner, 2026-12-09; MALLAS § 5 corrected): the Semillero banks are one per
  subject and the olympiad already copies them, so a question written for the olympiad would enter
  twice, once with an id no student needs. The olympiad generator adds them after the course's own
  items.
- Reserved? → no: a student trains with them (encargo 04). The committee's unseen questions stay
  the only reserved ones (FR-035, FR-050).
- Ids → `OLI<g>-PR-` and a hash of topic, statement and options, as S11's: a batch can be
  reordered or split. No bank id starts with `PR-`, so a practice id never looks like a copy.
- A published practice id no batch yields stays, retired, as the bank last held it (FR-011): the
  olympiad generator rebuilds a copy from its source, but a practice question has none in the bank.
- The first batch (builder, `constructor-delivery-02.json`): 25 number-theory questions for 10.°.
  The planner solved every key and checked each by exhaustive search: none wrong, no doubt.
- The second batch, 25 counting and probability questions for 10.°, is written by the planner at
  the owner's request (2026-12-09), each key computed by exhaustive count; the builder goes on
  with Geometría. It needs no change to the generator.
- The third batch, 25 geometry questions for 10.°, is likewise the planner's, at the owner's
  request, each key checked with coordinates; text only, no figure.
- The fourth batch, 25 algebra and functions questions for 10.°, is the planner's too, at the
  owner's request, each key computed exactly or by search.
- The fifth batch, 15 logic and reasoning questions for 10.°, is the planner's too, at the owner's
  request, each key checked by exhaustive search over every case. It completes 10.°.
- The sixth batch, the first for 11.°, 25 number theory questions, is the planner's too, at the
  owner's request, each key computed exactly or by search; it leans on 11.° ideas (sequences,
  Wilson's theorem, a function's period, Pell's equation).
- The seventh batch, 25 counting and probability questions for 11.°, is the planner's too, at the
  owner's request, each key checked by exhaustive count or an exact sum; it leans on 11.° ideas
  (recurrences, the binomial theorem, conditional probability, a geometric probability).
- The eighth batch, 25 geometry questions for 11.°, is the planner's too, at the owner's request,
  each key checked with coordinates; it leans on 11.° ideas (optimising with means, a series of
  areas, Ptolemy's theorem, addition formulas, a locus, eccentricity).
- The ninth batch, 25 algebra and functions questions for 11.°, is the planner's too, at the
  owner's request, each key computed exactly (sympy) or by search; it leans on 11.° ideas
  (logarithms and exponentials, inequalities between means, a functional equation, series,
  recurrences, Vieta's relations).
- The tenth batch, 15 logic and reasoning questions for 11.°, is the planner's too, at the owner's
  request, each key checked by exhaustive search. It completes encargo 04: 230 questions,
  `check_encargo_04.py --final` passes.

### Session 2026-12-09 (delivery RC)

- Which questions? → the first cycle the owner approved with the content map
  (`Implementacion/MAPA_CONTENIDO_10_11.md` § 5, step 3): T10.F3 and T10.F4 of 10.°, C11.D1 and
  C11.P2 of 11.°, as many as § 4's «Falta» column says (8 + 7 + 7 + 7 = 29), with the map's goal per
  subtopic: at least two items ≥ 1100 and at most half routine (MALLAS § 6).
- Who writes them? → the planner, at the owner's request (2026-12-09), in encargo 03's format and
  files (`items/source/mapa_10_11/nuevos/`), each key computed and asserted by a script. They enter
  through FR-077 and FR-072 with no change to either generator.
- Their named errors? → the error catalogue (`catalogo_errores_10_11.json`) gains the four
  subtopics, and encargo 03's checker their files and quotas, so the builder can write the next
  batches against the same lists.
- One figure (the graph of a derivative), drawn from its formula.

### Session 2026-12-10 (delivery EL)

- Which questions? → the next subtopics of the map's priority 1 (§ 4) still at zero: C11.F5
  «exponencial y logarítmica» (7 questions, goal 6) and C11.L1 «sucesiones y aproximación» (6, goal
  6). C11.L1 also takes the questions of the exploratory section C11.L0, as the map says.
- How hard? → at least three items ≥ 1100 per subtopic (the coordinator's 3–4, above the map's
  two), at most half routine, and encargo 03's shares per topic (each difficulty band a fifth).
- Same path as RC: encargo 03's files (`funciones_01`, `limites_01`), the error catalogue and the
  checker gain the two topics, FR-077 and FR-072 unchanged.

### Session 2026-12-10 (delivery PE)

- Which questions? → the last subtopics of the map's priority 1 (§ 4) still at zero: C11.F6
  «coordenadas polares» (7 questions, goal 6, with the map's notion of spherical coordinates) and
  C11.L2 «error y precisión» (7, goal 6).
- And the inherited ones? → the coordinator asked, if it fitted, for hard items in the «Funciones»
  and «Límites» subtopics that had none (map § 4, priority 3): one item ≥ 1100 each in C11.F1–F4 and
  C11.L3–L5, with a demand tag; the inherited items keep theirs untouched.
- Same path as EL: new files `funciones_02` and `limites_02`; the error catalogue gains the nine
  subtopics' errors and the checker their quotas; FR-077 and FR-072 unchanged.

### Session 2026-12-11 (delivery ES)

- One course or two? → two, «Estadística 10.°» and «Estadística 11.°» (owner, 2026-12-11: «son dos
  cursos»). Block Colegio, as Precálculo y cálculo.
- Where do the questions come from? → assumption of the planner, for the owner to review: the 107
  statistics and probability items of Saber 11 and of the university course «Probabilidad» that
  fit a subtopic of the map are copied (an id never changes course, FR-011), and the 103 the map
  lists as missing are written new, in the order of the map's three priorities.
- Rating and route? → the courses rate per coarse topic like every course, and walk the
  statistics map's own route (FR-109), as 10.° and 11.° walk theirs, with the same assumptions
  (free walk, a step done with 5 answers and 70 %). Neither Olimpiada nor Semillero copies them.
- Too much routine? → the copies of `probabilidad` are routine; 29 more new questions of
  interpretation, modelling and argumentation bring every subtopic to at most half (FR-110).

### Session 2026-12-10 (delivery SM)

- What is Semillero here? → the block of the semillero matemático (spec 001 FR-028k): one course
  per subject of `SEMILLERO_SUBJECTS` and grade, for a semillero student of that grade only. In 10.°
  and 11.° the twelve courses held 1–4 items each (MALLAS § 4), so no topic could hold a rating. The
  owner approved filling them (2026-12-10).
- What goes in, and what not? → enrichment problems of each subject at the grade's level (DBA and
  standards of 10.°–11.°), from accessible to demanding, in school contexts. Not the olympiad's own
  practice of encargo 04 (decision of delivery OP: it goes to the olympiad course, which already
  copies these banks), and not the 10.° trigonometry of encargo 06 (PR #234). No statement may
  repeat one already written anywhere in the bank or its sources.
- How many? → assumption of the planner, for the owner to review: 12 new questions per course
  (144), two coarse topics per course of 6 each, so each new topic reaches the five items a rating
  needs (FR-043), with check_encargo_03 --final's shares: each difficulty band (< 900, 900–1199,
  ≥ 1200) at least a fifth, interpretation and argumentation at least 20 % each, modelling at least
  10 %, at most half routine.
- The old items? → they keep their ids and fine topics (FR-011): no regroup. They stay in the bank,
  first and as written, and are corrected there; only the `SEM<g>-` items are the generator's.
- Named errors without a catalogue: `catalogo_errores_10_11.json` covers the Colegio map, not these
  subjects, so each wrong option names its error in free text (three different per question).

### Session 2026-12-10 (delivery FC)

- Where does the student see a card? → on the course map and after a wrong answer (owner,
  2026-12-10, option «Mapa + aviso al fallar»): under the map's trail, each topic lists the cards
  of its subtopics, each opening a screen of its own; in practice, an item of a subtopic with a
  card offers «Repasa la ficha» after a wrong answer, opened in place so the session goes on.
  Rejected: a screen before a topic's practice (practice is per topic and cards per subtopic) and
  the map alone.
- Where do the cards live? → where their authors write them, `Implementacion/fichas_10_11/`, in
  the README's format; the API reads them once per process. No table and no migration: a card is
  text, and its id stays out of the bank (map assumption [S1]).
- Which course shows a card? → any whose live items carry its topic and subtopic, so Olimpiada 11.°
  shows the «Funciones» cards it copies (O11).
- What is left out of the student's view? → internal codes: the error's catalogue tag and the
  map ids a card cites in passing («(T10.F2)»).
- The lessons without a rating of the map (C11.R0, C11.L0) can use the same format later; they
  name no practice subtopic, so they wait for their own place on the map (delivery LE).

### Session 2026-12-10 (delivery LE)

- How do the entry lessons reach the student? → by FC's path (coordinator's note, owner away; the
  pull request marks it as an assumption): the same folder and header, a line «**Va en:** «Curso» →
  Tema» instead of «Para practicar», listed on the course map first among their topic's cards with
  a «Lección de entrada» tag, and a screen of their own. Rejected: eleven-block nodes (V2-R11),
  because «Precálculo y cálculo» has no lesson route and building one is a far larger delivery.
- Do they offer «Repasa la ficha» in practice? → no: they name no subtopic and the map calls them
  lessons, not review (map assumption [S6]).
- Which course shows a lesson? → any with live items of its topic, so Olimpiada 11.° shows C11.R0
  too («Números reales y desigualdades», O11).
- Tags: a lesson names an error's tag for its authors only in parentheses, «(`etiqueta`)», which
  the reader removes; any other backtick is an error, so no tag reaches the student. C11.R0's tags
  are the Álgebra básica route's focal misconceptions, not the 10.°–11.° catalogue's, so CI does not
  check them against that catalogue.
- Tables: a card or lesson may hold a Markdown table, read as a block of its own (C11.P2's table
  was drawn as one paragraph before).

### Session 2026-12-11 (delivery EE)

- Why now? → the statistics courses (ES) walked their trail with no entry lesson
  (REVISION_ESTADISTICA_1, assumption 4: their map had no «Apartado» rows). The owner asked for
  them right after EN, through the coordinator.
- Same shape as EN (assumption, already accepted there): one lesson per topic, ids `<letter>0`
  (E10.M0, C0, D0, P0; E11.E0, T0, P0, R0), a historical scene, four stops with something to
  compute, a closing table, the subtopic cards' catalogue errors, the answers at the end.
- Where? → an «Apartado» table in `MAPA_ESTADISTICA_10_11.md` § 3 right before each unit's
  subtopic table (one topic per unit). The route and lesson readers already took `E10`/`E11` ids
  and the statistics map: no code changes; FR-102's test now walks the four courses.

### Session 2026-12-11 (delivery LI)

- Where does KatIA go in a lesson? → at its head, under the first italic line (assumption, owner
  asked only for the slots): the image plan already named a lesson header, and «La escena» is not
  in every lesson (C11.R0 has none).
- Which picture? → C11.R0 and C11.L0 had prompts (`09-pc11-newton-leibniz.md`); the nine map
  lessons of EN get one prompt each in `08-…` and `09-…`, in the world of their unit; the eight
  statistics lessons reuse their unit's image (`10-estadistica.md`), whose scenes are the lessons'
  own (assumption: nine images more than the approved phase 1, none more for statistics).
- What does the student see before the art exists? → nothing: the API leaves the block out until
  the WebP is in `frontend/public/leccion/…`, so a deploy never shows a broken picture and the art
  appears with the deploy that adds it, with no edit to the lesson.

### Session 2026-12-11 (delivery EN)

- Which lessons were missing? → every topic but «Números reales y desigualdades» (C11.R0) and
  «Límites y continuidad» (C11.L0): a subtopic step offered practice and a card, never a lesson.
  The owner chose «escribir las lecciones de 10.° y 11.°» and left; the pull request marks what
  follows as assumptions.
- One lesson per subtopic or per topic? → per topic (assumption): a card already explains each
  subtopic, and LE places a lesson at the start of a topic («Va en» names a topic, FR-091). Nine
  new lessons: T10.A0, R0, O0, F0, I0, G0 and C11.F0, D0, P0, ids `<letter>0` as C11.R0 and C11.L0.
- Shape? → C11.L0's: a historical scene, four or five stops with something to compute before the
  conclusion, a closing table that names where each idea is practised, the subtopic's catalogue
  errors in parentheses, and the answers at the end. Numbers are not those of a bank question.
- Where on the trail? → an «Apartado» table right before the topic's first subtopic; the units
  with three topics (10.° N1) and two (11.° N4) split their subtopic table so the lesson sits
  between them. The route reader already reads several tables per unit: no code changes.
- The 44 graphs of `items/source/graficas_10_11/` stay out (assumption): they are graded graph
  items, and a lesson's blocks are text, tables and formulas; drawing a graph in a lesson is a
  screen change of its own.

### Session 2026-12-20 (delivery HE)

- What comes after Precálculo? → both statistics courses («sigue», 2026-12-20), in one pull request,
  as the proposal planned.
- Whose story? → the proposal's: an old city records office whose registrar asks whether a part
  can tell something true of the whole; 10.° gathers the tools, 11.° learns when a conclusion
  holds. The guides are the cats of each unit's picture. As in HN and HP, no historical person
  appears as a character: KatIA tells their work.
- The statistics units had pictures (encargo 11) but their scenes opened with the title alone →
  each now opens with its KatIA picture (FR-121), the same one its entry lesson shows.

### Session 2026-12-20 (delivery HP)

- What comes after Trigonometry? → Precálculo y cálculo («Seguir con Precálculo», 2026-12-20), in
  its own pull request, on HN's portal with no change to the screen.
- Whose story? → the proposal's: KatIA brings Jan's question from 10.° (why Mars follows an
  ellipse) to a study with two desks, one English and one German, that chase the same idea; the
  guides are the cats of each unit's picture (Tobías in London, 1673; Hanna, the copyist; Martha
  on the farm of 1665; Lotte in the study at dawn). No historical person appears as a character:
  KatIA tells their work.
- C11.R0 had no «La escena» → it gets one (KatIA's chest from Bagdad, al-Juarismi), so the five
  entry lessons are told the same way.

### Session 2026-12-19 (delivery HN)

- Does 10.°/11.° tell a story like 8.°'s Álgebra? → not yet (planner's comparison, 2026-12-19): the
  world is drawn, but no conflict ties the stops, KatIA does not speak, no guide, no «Antes de
  entrar». The owner asked for a proposal built on the places of each unit's pictures; the proposal
  gives each course a thread (Trigonometry: «la carta que no cierra»), each unit a guide, a piece
  to find and three warm-up questions.
- What goes in first? → a pilot, Trigonometry's unit 1, written as text and approved by the owner
  («el guion», 2026-12-19); then the rest of Trigonometry in the same pull request («Seguimos»,
  2026-12-20). The other three courses follow, one pull request per course.
- Where does the story live? → beside the unit's picture, in `unitPortals.ts`, as the covers do
  (PU); the warm-up questions are checked in the page, never stored and never rated, as Kemet's
  (they lock nothing). The entry lessons keep their history; only who tells it changes.

### Session 2026-12-19 (delivery PU)

- Which covers? → asked for the 10.° and 11.° covers, the owner learned they already existed: the
  builder drew them on 2026-12-11 and 12 (prompts `08-trig10-pilotos-kepler.md` and
  `09-pc11-newton-leibniz.md`, branch `codex/011-katia-pilots`) and nobody published them. She
  answered «Ponerlas en la app».
- Where do they go? → the planner's proposal, sent to her before her answer: each unit's picture
  at the head of its scene (EU), as 8.°'s scenes open with their place. The course cover goes at the
  head of the route map; the course cards keep their banners (title and formula), which all courses
  share in one style.
- Statistics? → its cover (`e-00-portada-katia`, already served and unused) heads both statistics
  maps. Its unit pictures already open its entry lessons, which are cards of the same scene, so its
  scenes repeat none.

### Session 2026-12-23 (delivery PD)

- Why? → the owner teaches Trigonometría and Precálculo y cálculo with the route from 2027-01-18,
  30 to 40 students a group. Writing her first-day guide from the code found that the console
  shows the learning path only for Preálgebra and the olympiads (spec 003 L4, `lesson_course`):
  for a route course she saw ratings, accuracy and «Por subtema», never the steps. She answered
  «Sí, prepáralo».
- Where? → in the two places she already opens: the student's panel of the dashboard (a section
  «Pasos del mapa», under the learning path, hidden for a course without a route) and a group's
  panel in «Grupos» (a section «Pasos del mapa» before the roster). No new screen.
- What states? → the student's own: the same computation as their map (`_course_route`, FR-094,
  FR-117, FR-128), so the teacher never reads a state the student does not see. No objective,
  card or lesson is sent: the teacher's preview of the map already shows them.
- Which students make a group? → those the dashboard links to it (spec 006 FR-040): by main group
  or by an enrolment through the group, so a student in two of her groups counts in both.
- The rule's text: the step sheet still said only «5 respuestas y 70 %» after delivery VE; it now
  says both ways, with the server's numbers (FR-133).

### Session 2026-12-10 (delivery RM)

- What does the student walk in 10.° and 11.°? → the map's own order (owner, 2026-12-10: «no
  tenemos un mapa para transitar así como el que está en octavo»). The 8.° course walks its
  lesson route on the trail; the 10.° and 11.° courses showed a trail of five or six topics sorted
  by mean difficulty, with no sequence (QA report of 2026-12-09). Now their trail is the map's
  route: one step per subtopic in the order of § 3, the entry lessons where § 3 puts them, grouped
  by the map's units (N1 … N4), the same trail component as 8.°.
- Where does the route come from? → `Implementacion/MAPA_CONTENIDO_10_11.md` § 3, read once per
  process, as the cards are: the map is the one list of subtopics (§ 0) and its ids stay out of
  the bank and out of the student's view ([S1]). CI checks that the route and the closed lists
  (`mapa_10_11.py`) hold the same subtopics.
- Is the route locked by prerequisites? → no (assumption, owner away; the pull request marks it):
  the walk is free, as practice does not depend on a route (spec 001; spec 003 N4). The trail
  marks where to go next and a step's sheet names its prerequisites as advice.
- When is a step done? → a subtopic when the student has at least 5 valid answers of it with at
  least 70 % right (assumption: the rating is per topic, so a subtopic has none; these are the
  study report's counts, FR-042). An entry lesson is done once the student marks it read with
  «Terminé la lección» (or «Practicar») at its end (FR-097). First version counted it done once a
  later step had answers; the app test of 2026-12-10 found that a lesson never opened then showed
  as done, so the student's own mark replaced it.
- Where does «¡Aquí!» go? → in the label of the current step, not as a balloon over its node:
  the balloon covered the last line of the previous step's label (app test of 2026-12-10).
- What does a step open? → a subtopic opens a sheet: what the student will be able to do (the
  map's objective, without DBA or ids), the prerequisites, their answers so far, «Practicar» —
  practice of that subtopic, rated under its topic as before — and «Leer la ficha» when it has
  one. An entry lesson opens its screen.
- Which steps appear? → a subtopic with live items in the course; an entry lesson when the course
  has live items of its topic (FR-091). A subtopic still without items waits off the trail.
- The topic nodes do not leave: under the trail, as in 8.°, they are the optional adaptive
  practice by topic, with their rating; the «Fichas de repaso» section stays.
- Olimpiada 10.° and 11.° keep their map as it was: their bank mixes topics of several courses and
  has no route of its own.

### Session 2026-12-29 (delivery MB)

- Q: Can a teacher load questions into the bank? → A: not until now: IM is the admin's and only for
  the olympiad. A first idea, a spreadsheet the teacher uploads, was dropped once the teacher who
  asked for it was heard: he wants to write his questions one by one, with LaTeX and images, and
  draw his exams from them (the team's teacher, 2026-12-29).
- Q: Does someone review them before students see them? → A: no: they reach only the exams of
  their author's groups, as the open questions of spec 006 AB already do. No AI checks the key.
- Q: Where do they live? → in the database only, as IM's: the bank sync, the id manifest and the
  orphan repair (FR-034) never touch them. They are always reserved (FR-035), so practice, the
  diagnostic, the League and the map never serve them, and they rate no one.
- Q: What happens to a question a student has already met? → it does not change, as a started
  template keeps its items (spec 006 FR-031): the teacher makes a copy and changes that.
- Q: How is an option that is an image stored (MC)? → as a text, `![description](address)`, with
  the address of an image in FR-054's store. The answer a student marks is an option's text, and
  every reader compares it as such; a second list of images beside the options would have to be
  kept in step with it in each of them.
- Q: May an option carry text and an image? → no: one or the other, as in the approved sketch.
- Q: Can a teacher delete a question students have already met (MD)? → yes. Asking them to archive
  its exams first would hide those exams' results from the screen, so the question leaves the bank
  and the exams already started go on with it. One nobody has started still holds it: there the
  teacher can take it out.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - What already holds keeps holding (Priority: P1) — A

**Why this priority**: the validator, the sync and the calibrator were fixed on 2026-10-20; they
stay fixed while the rest changes.

**Independent Test**: the existing unit, API and integration tests named in § Traceability.

**Acceptance Scenarios**:

1. **US1-AS1** — **Given** a bank item with a LaTeX command written with one backslash, an empty
   topic, a numeric id, malformed tags, a missing image or a course outside the map, **When** CI
   validates the bank, **Then** the validator fails naming the item; a well-formed item passes.
2. **US1-AS2** — **Given** a bank sync that fails on SQLite, **When** another writer opens the
   database, **Then** it is not locked.
3. **US1-AS3** — **Given** an id present in two bank files, **When** either engine syncs, **Then**
   both keep the last file's item.

### User Story 2 - The validator catches what would mislead a student (Priority: P1) — V

**Why this priority**: a fractional or out-of-range difficulty, an item silently moved to another
topic, or an EPA8 file edited by hand all reach students today without CI noticing.

**Independent Test**: the validator run on temporary banks, as CI runs it.

**Acceptance Scenarios**:

1. **US2-AS1** — **Given** an item whose difficulty is 350, 2100, 900.5 or `true`, **When** CI
   validates the bank, **Then** it fails; an integer in 400–2000 passes.
2. **US2-AS2** — **Given** an id in the committed manifest whose course or topic changed in the
   bank, **When** CI validates the bank, **Then** it fails naming the id and both values; a new id
   passes once added to the manifest.
3. **US2-AS3** — **Given** an EPA8 bank file that differs from what `build_epa8_bank.py` generates,
   **When** the bank job runs, **Then** it fails.

### User Story 3 - One catalogue of courses (Priority: P2) — C

**Why this priority**: the block and name of each course are copied in both repositories and the
validator reads them by parsing source; ten courses take their name from their first item's topic.

**Independent Test**: the catalogue module, both repositories and the validator on the real bank.

**Acceptance Scenarios**:

1. **US3-AS1** — **Given** the catalogue module, **When** either repository syncs or the validator
   runs, **Then** each uses the catalogue's block and name for every course, and a course without
   an explicit name fails validation.
2. **US3-AS2** — **Given** a file `items/bank/semillero/<subject>_semillero_<g>.json`, **When** it
   is synced, **Then** its course is in block «Semillero» for grade *g* without a map entry.

### User Story 4 - A wrong item leaves circulation; an edited difficulty takes effect (Priority: P2) — L

**Why this priority**: today a wrong item cannot be removed — dropping it from the JSON leaves it
served — and a corrected difficulty in the bank is ignored.

**Independent Test**: both engines sync a bank with a retired item and an edited difficulty; the
practice, exam and PvP item reads are checked.

**Acceptance Scenarios**:

1. **US4-AS1** — **Given** an item marked `"retired": true`, **When** it is synced, **Then** it is
   no longer offered in practice, in a new exam or in a PvP match, its row and its attempts stay,
   and its rating history is unchanged.
2. **US4-AS2** — **Given** an item calibrated by use to 1234 whose bank difficulty changes from
   900 to 700, **When** it is synced, **Then** its difficulty is 700; **Given** the bank value
   untouched, **Then** it stays 1234.
3. **US4-AS3** — **Given** the recalibration script run without `--apply`, **When** it finishes,
   **Then** it prints counts and writes nothing; with `--apply`, every change is recorded with the
   item, the previous and new difficulty, the source and the time.

### User Story 5 - The rating counts a topic, the study report sees the subtopic (Priority: P1) — T

**Why this priority**: with one item per topic, one lucky answer fixes a topic's rating for good,
the course rating weighs areas by how many fine labels they have, and the teacher reads 59 rows of
one answer each. The fine label is still wanted, for study.

**Independent Test**: both engines sync the regrouped EPA8 bank; practice, ratings and the study
report are checked.

**Acceptance Scenarios**:

1. **US5-AS1** — **Given** EPA8 item P01, today «Pensamiento aleatorio — porcentaje sobre un
   total», **When** the regrouped bank is synced, **Then** its `topic` is «Pensamiento aleatorio»
   and its `subtopic` is «porcentaje sobre un total», and EPA8 has five topics.
2. **US5-AS2** — **Given** a student who answers P01 and P05 (both «Pensamiento aleatorio»),
   **When** the ratings are read, **Then** both answers move the one rating of «Pensamiento
   aleatorio», and no rating is keyed by a subtopic.
3. **US5-AS3** — **Given** a student's answers on items of subtopic «porcentaje sobre un total»,
   **When** the study report is read, **Then** it shows the results per subtopic, across courses.
4. **US5-AS4** — **Given** a topic with fewer than 5 items, **When** the validator runs, **Then**
   it warns, naming the topic, and does not fail.

### User Story 6 - An unseen question for a test (Priority: P1) — R

**Why this priority**: the olympiad's virtual phases are templates taken from home; a question a
student could have practised measures memory, not reasoning.

**Independent Test**: both engines sync a bank with a reserved item; the practice, diagnostic,
exam and PvP reads skip it, and a teacher's template serves it.

**Acceptance Scenarios**:

1. **US6-AS1** — **Given** an item marked `"reserved": true`, **When** it is synced, **Then**
   practice, the diagnostic, a standard exam, PvP, the map and the block counts never offer it.
2. **US6-AS2** — **Given** that item, **When** a teacher builds a template, **Then** the catalogue
   lists it, the template may hold it, and a student who starts the template gets it.
3. **US6-AS3** — **Given** the mark removed or set to `false`, **When** the bank is synced,
   **Then** the item is served everywhere again.

### User Story 7 - One olympiad course per grade (Priority: P1) — O

**Why this priority**: the olympiad's virtual phases are templates of one course; each grade's test
mixes arithmetic, algebra, geometry, logic, counting and probability, which Oulad keeps apart.

**Independent Test**: both engines sync the six olympiad banks; a semillero student of grade 8
lists, enrols in and practises «Olimpiada 8.°», and the generator's `--check` passes.

**Acceptance Scenarios**:

1. **US7-AS1** — **Given** the synced bank, **When** a semillero student of grade 8 opens the
   catalogue, **Then** «Olimpiada 8.°» is listed — and not for grade 9 — and practising it serves
   its copies of the grade's Semillero items and of Álgebra básica and Evaluar para Avanzar 8.°.
2. **US7-AS2** — **Given** a copy answered in the olympiad course, **When** the answer is saved,
   **Then** the olympiad course's topic rating moves and the source course's does not.
3. **US7-AS3** — **Given** the committed olympiad banks, **When** CI runs the generator's
   `--check`, **Then** it passes, and a bank edited by hand fails it.

### User Story 8 - The committee's questions without a developer (Priority: P1) — IM

**Why this priority**: the olympiad's committee writes about 800 unseen questions; each round of
corrections cannot wait for a change to the repository and a deploy.

**Independent Test**: both engines take an admin's import of a JSON file and an image: the review
stores nothing, the import stores each question reserved in its grade's olympiad course, a
template's catalogue lists it and practice does not.

**Acceptance Scenarios**:

1. **US8-AS1** — **Given** the committee's file with an image, **When** the admin reviews it,
   **Then** each question shows its course and nothing is stored; **When** the admin imports it,
   **Then** each new question is stored reserved in the olympiad course of its grade with its image,
   a teacher building a template sees it, and practice never; the same file again stores nothing.
2. **US8-AS2** — **Given** a file with a question in error (a correct option not among the options,
   an image that cannot be read), **When** the admin reviews it, **Then** the question is named
   with its reason, and the import stores nothing until the file has no error.
3. **US8-AS3** — **Given** an imported question with a mistake, **When** the admin retires it,
   **Then** no new template nor attempt serves it and its history stays; the admin can serve it
   again.

### User Story 9 - Drafts instead of a blank page (Priority: P2) — BR

**Why this priority**: the committee's questions need wrong options that diagnose an error; the
textbook extraction already has thousands of statements with their answer and difficulty, and
none with options.

**Independent Test**: the script, run on the extracted books, writes files the import reads; a
question with its «borrador» mark is refused, and the same question without it is new.

**Acceptance Scenarios**:

1. **US9-AS1** — **Given** the extracted grade-8 books, **When** the script runs, **Then** each
   statement with one checkable answer that needs nothing the draft lacks becomes a question in the
   import format — grade 8, the unit's topic, the book's section as subtopic, the statement in
   LaTeX, its answer and three wrong options each with the error it comes from, its difficulty on
   the platform's scale, its source and what to review — one file per book and unit, every question
   marked «borrador»; the rest are counted by reason.
2. **US9-AS2** — **Given** a file with a draft still marked «borrador», **When** the admin reviews
   it, **Then** the question is an error naming the mark and nothing can be imported; **When** the
   committee removes the mark, **Then** the question is new.

### User Story 10 - Training for Saber 11 (Priority: P1) — S11

**Why this priority**: the Icfes test closes school; the platform has no course for it.

**Independent Test**: the generator, run on a batch, writes the bank with the question's category,
subtopic and readable tags, refuses a question off the framework's lists, and `--check` fails when
the bank was edited by hand.

**Acceptance Scenarios**:

1. **US10-AS1** — **Given** a batch in `items/source/saber11/`, **When** the generator runs,
   **Then** each question without a doubt enters `items/bank/saber11_matematicas.json` with its id
   `S11-…`, its category as topic, its subtopic, and its competence, context and kind of content as
   tags, its image as WebP; a question carrying `duda` is listed and left out.
2. **US10-AS2** — **Given** a question corrected after it was published, **When** the generator
   runs, **Then** the corrected one has a new id and the published one stays in the bank, retired.

### User Story 11 - The 10.° course follows its map (Priority: P1) — RG

**Why this priority**: one topic for a whole year hides where a student stands; the map has six,
and new items (cónicas, oblicuángulos) arrive under them.

**Independent Test**: the bank's 10.° items each carry a topic and subtopic of the map; the CI
accepts the manifest change only as recorded; the repair copies a rating to every new topic.

**Acceptance Scenarios**:

1. **US11-AS1** — **Given** the regroup recorded in `items/topic_regroups.json`, **When** the bank
   is validated and the manifest compared with its base, **Then** every item of `trigonometria`
   and every olympiad copy of one is on its recorded topic with a subtopic of the map, and the
   comparison passes; **When** any other entry changes, **Then** it fails as before.
2. **US11-AS2** — **Given** a student with a rating on «Trigonometría», **When** the repair runs
   with `--apply`, **Then** each of the six topics starts at that rating and RD, approximate, the
   course rating is the same, the old row is archived, and a second run finds nothing.

### User Story 12 - An 11.° course that follows its map (Priority: P1) — PC

**Why this priority**: 11.° has no Colegio course; `calculo_diferencial` is a university course
with one topic, and the year's first two terms (reals, functions) are not calculus.

**Independent Test**: the generator, run on the assignment and a batch, writes the bank with each
item on the map; `--check` fails when the bank was edited by hand.

**Acceptance Scenarios**:

1. **US12-AS1** — **Given** the builder's assignment of `calculo_diferencial`, **When** the
   generator runs, **Then** each item assigned to 11.° is in `items/bank/precalculo_calculo.json`
   as `PC11-<id>` with its source's statement, options, answer and difficulty and the assigned
   topic and subtopic, a university item is not, and `calculo_diferencial` is unchanged.
2. **US12-AS2** — **Given** a batch of new 11.° questions, **When** the generator runs, **Then**
   each question without a doubt enters with its id `PC11-…`, its topic and subtopic and its
   demand as a tag; a 10.° question is left for its own course.

### User Story 13 - The 11.° olympiad trains the year's first two terms (Priority: P1) — O11

**Why this priority**: the 11.° olympiad held only trigonometry and algebra; reals, inequalities and
functions — the 11.° map's first two terms — were missing.

**Independent Test**: the committed 11.° olympiad bank holds a copy of each reals and functions
item of «Precálculo y cálculo» and none of its limits or derivatives.

**Acceptance Scenarios**:

1. **US13-AS1** — **Given** «Precálculo y cálculo», **When** the olympiad generator runs, **Then**
   `olimpiada_11` holds a copy `OLI11-<id>` of each of its items on «Números reales y
   desigualdades» or «Funciones», none on its other topics, and `olimpiada_10` none of it.

### User Story 14 - Oblique triangles and conics in the 10.° course (Priority: P1) — TG

**Why this priority**: the 10.° map's fourth term, analytic geometry and conics, had no item, and
oblique triangles five; neither topic could hold a rating.

**Independent Test**: the generator, run on the base and the builder's files, writes the bank
with the base first and each new question on the map; `--check` fails when the bank was edited by
hand.

**Acceptance Scenarios**:

1. **US14-AS1** — **Given** the base and encargo 03's 10.° files, **When** the generator runs,
   **Then** `items/bank/trigonometria.json` holds the base as written, then each new question
   without a doubt as `TG10-…` with its topic, subtopic, demand tag and figure, and every subtopic
   of «Geometría analítica y cónicas» has items.
2. **US14-AS2** — **Given** the new bank, **When** the olympiad generator runs, **Then**
   Olimpiada 10.° and 11.° hold a copy of each new question.

### User Story 15 - The olympiad trains its own topics (Priority: P1) — OP

**Why this priority**: Olimpiada 10.° and 11.° were, but for one question per topic, copies of
their Colegio courses; number theory, counting, geometry and logic — what an olympiad asks — had
nothing to train on.

**Independent Test**: the olympiad generator, run on a batch, writes each question into its
grade's olympiad bank on the encargo's closed lists; `--check` fails when the bank was edited by
hand.

**Acceptance Scenarios**:

1. **US15-AS1** — **Given** a batch of encargo 04 for 10.°, **When** the olympiad generator runs,
   **Then** `olimpiada_10` holds each of its questions without a doubt as `OLI10-PR-…` with its
   statement, answer, difficulty, topic and subtopic, not reserved, and `olimpiada_11` none of
   them.
2. **US15-AS2** — **Given** a question with a doubt, **When** the generator runs, **Then** it is
   listed and left out of the bank.

### User Story 16 - Rate of change in 10.° and 11.° (Priority: P1) — RC

**Why this priority**: the content map's first cycle; four subtopics a DBA asks for had no item
(C11.D1 one), and 11.°'s derivative topics had no hard item for a strong student.

**Independent Test**: count the live items of each of the four subtopics in the committed banks,
their difficulties and their demand tags.

**Acceptance Scenarios**:

1. **US16-AS1** — **Given** the committed banks, **When** the four subtopics of the first cycle are
   counted, **Then** each holds at least its map goal of live items, at least two of difficulty
   ≥ 1100, and its new questions carry a demand tag, at most half of them «Rutina».

### User Story 17 - Exponential functions and sequences in 11.° (Priority: P1) — EL

**Why this priority**: the content map's second cycle; Saber 11 asks for both and the bank had no
item of either.

**Independent Test**: count the live items of the two subtopics in the committed bank, their
difficulties and their demand tags.

**Acceptance Scenarios**:

1. **US17-AS1** — **Given** the committed bank, **When** «exponencial y logarítmica» and
   «sucesiones y aproximación» are counted, **Then** each holds at least its map goal of live
   items, at least three of difficulty ≥ 1100, all with a demand tag, at most half «Rutina».

### User Story 18 - Polar coordinates, error and precision, and hard items in 11.° (Priority: P1) — PE

**Why this priority**: the content map's third cycle closes its priority 1 in 11.°; DBA 4 and 6 ask
for both subtopics, and the bank had no item of either nor a hard item in seven inherited ones.

**Independent Test**: count the live items of the nine subtopics in the committed bank, their
difficulties and their demand tags.

**Acceptance Scenarios**:

1. **US18-AS1** — **Given** the committed bank, **When** «coordenadas polares» and «error y
   precisión» are counted, **Then** each holds at least its map goal of live items, at least three
   of difficulty ≥ 1100, all with a demand tag, at most half «Rutina»; and each of «dominio y
   rango», «clasificación y propiedades», «transformaciones de gráficas», «composición e inversa»,
   «cálculo de límites», «límites al infinito y asíntotas» and «continuidad» holds at least one
   live item of difficulty ≥ 1100.

### User Story 19 - A card to read before and after a mistake (Priority: P1) — FC

**Why this priority**: the map's «contenido complementario» front: six cards were written and no
student could see them.

**Independent Test**: a course whose items carry a mapped subtopic with a card; open its map, the
card and a practice item of that subtopic.

**Acceptance Scenarios**:

1. **US19-AS1** — **Given** a course with live items of a subtopic that has a card, **When** an
   enrolled student opens its map, **Then** the topic's node names the card; a topic with none
   names none.
2. **US19-AS2** — **Given** that card, **When** an enrolled student or the course's teacher opens
   it, **Then** they read its sections without the catalogue tag; a student not enrolled gets 403,
   and a card whose subtopic the course has no live item of, 404.
3. **US19-AS3** — **Given** a practice item of that subtopic, **When** it is served, **Then** it
   names its card, which the screen offers after a wrong answer; an item of another subtopic names
   none.

### User Story 20 - A short lesson before inequalities and before limits (Priority: P2) — LE

**Why this priority**: the owner added two entry lessons to the approved map (2026-12-09): a brief
review of algebraic expressions before inequalities and an exploration of the infinitesimal before
limits. They carry no rating, so the bank alone could not show them.

**Independent Test**: a course with live items of «Límites y continuidad»; open its map and the
lesson.

**Acceptance Scenarios**:

1. **US20-AS1** — **Given** a course with live items of a topic that has an entry lesson, **When**
   an enrolled student opens its map, **Then** the topic names the lesson first, marked as a
   lesson; a topic with none names none.
2. **US20-AS2** — **Given** that lesson, **When** an enrolled student opens it, **Then** they read
   its sections in order without any catalogue tag; a student not enrolled gets 403, and a lesson
   whose topic the course has no live item of, 404.

### User Story 21 - A trail to walk in 10.° and 11.° (Priority: P1) — RM

**Why this priority**: the owner saw the 8.° course's trail and found nothing like it in 10.° and
11.°: their map was a handful of topics with no order, so a student did not know where to start
or what comes next.

**Independent Test**: a course with the route of 11.° and live items of some of its subtopics;
open its map, answer items of one subtopic and open it again.

**Acceptance Scenarios**:

1. **US21-AS1** — **Given** a course with the 10.° or 11.° route, **When** an enrolled student
   opens its map, **Then** the route lists, in the map's order and by unit, the subtopics the
   course has live items of and the entry lessons of its topics, with no map id; the first step
   not done is the current one and the others are open or locked as FR-117 says (amended by
   delivery EU; before it, none was locked).
2. **US21-AS2** — **Given** a subtopic of that route, **When** the student has 5 valid answers of
   it with at least 70 % right, **Then** its step is done; fewer answers leave it as it was, and
   answers never complete an entry lesson.
3. **US21-AS3** — **Given** a subtopic step, **When** the student practises it, **Then** every
   item served is of that subtopic while it has any, and the answer moves the topic's rating as
   before.
4. **US21-AS4** — **Given** a course without a route (8.°, an olympiad), **When** its map is
   opened, **Then** it carries no route and draws as before.
5. **US21-AS5** — **Given** an entry lesson of the route, **When** the student finishes it with
   «Terminé la lección» or «Practicar», **Then** its step is done and the next step not done is
   current; a teacher's preview stores nothing.

### User Story 22 - Semillero 10.° and 11.° with enough to practise (Priority: P1) — SM

**Why this priority**: a semillero student of 10.° or 11.° opened a subject and found one to four
questions, each its own topic; no rating could settle and the olympiad course of the grade copied
almost nothing of its own.

**Independent Test**: run the generator on the committed sources and banks and count, per course,
the new questions, their topics, difficulty bands and demands; check the olympiads' copies.

**Acceptance Scenarios**:

1. **US22-AS1** — **Given** the sources of `items/source/semillero_10_11/`, **When** the generator
   runs, **Then** each of the twelve Semillero banks of 10.° and 11.° holds its hand-written items
   first, as written, then at least 12 new questions `SEM<g>-…` on its closed topics, each new
   topic with at least five live items, and the goals of FR-100 met.
2. **US22-AS2** — **Given** the new banks, **When** the olympiad generator runs, **Then**
   Olimpiada 10.° and 11.° hold a copy of each new question of their grade.

### User Story 23 - Statistics in 10.° and 11.° (Priority: P1) — ES

**Why this priority**: the 10.° and 11.° curricula (MALLAS, S4) keep statistics apart from
trigonometry and calculus, and no course held it: its items lay scattered in Saber 11 and a
university course.

**Independent Test**: run the generator on the committed sources and banks; count the items per
subtopic, their demand tags and difficulty; check each subtopic's ficha.

**Acceptance Scenarios**:

1. **US23-AS1** — **Given** `items/source/estadistica_10_11/`, **When** the generator runs,
   **Then** «Estadística 10.°» and «Estadística 11.°» hold the copies and the new questions, each
   item on the map's closed lists with one demand tag, and every subtopic at least three live
   items, two of them at 1100 or more, and at most half of them routine.
2. **US23-AS2** — **Given** the fichas folder, **When** it is read, **Then** each of the 29
   subtopics has one ficha whose error is in the catalogue.
3. **US23-AS3** — **Given** a student of either course, **When** they open the course map,
   **Then** the trail walks the statistics map's subtopics in its order.

### User Story 24 - A scene per unit that opens as the student walks (Priority: P1) — EU

**Why this priority**: the owner (2026-12-18) asked whether the 10.° and 11.° maps had copied 8.°'s
main scene, where every stop has its own picture and opens as the student advances; they had not.
She chose that the stops lock as in 8.°.

**Independent Test**: a course with the 11.° route and live items of steps of two units; open its
map, answer items of one step, open a unit's banner.

**Acceptance Scenarios**:

1. **US24-AS1** — **Given** a course with the route, **When** the student taps a unit's banner,
   **Then** the unit's scene lists its steps in the route's order, each card with its picture when
   it has one, a locked card grey with a lock and the step that opens it, and an open card opens
   what its trail node opens.
2. **US24-AS2** — **Given** the steps of a unit, **When** the student completes one, **Then** the
   next step of that unit opens; the first step of every unit is open from the start, whatever the
   units before it, and a step done before the lock stays done.
3. **US24-AS3** — **Given** a locked step, **When** the student asks for practice of its subtopic,
   opens its entry lesson or marks it read, **Then** the request is refused (403) and nothing is
   stored; a teacher's or admin's preview opens every step.

### User Story 33 - A teacher writes their own questions (Priority: P1) — MB

**Why this priority**: a teacher's exam is only as good as the questions they can put in it; what
the bank lacks, today they cannot add.

**Independent Test**: both engines take a teacher's question with an image; their exam form offers
it, no other teacher's does; a student of their group answers it in the exam.

**Acceptance Scenarios**:

1. **US33-AS1** — **Given** a teacher with a group on a course, **When** they write a question with
   its options, mark the correct one and save it, **Then** it is in their bank under that course,
   drawn as the student will see it; no other teacher reads it, and practice never serves it.
2. **US33-AS2** — **Given** a question with something missing (no correct option marked, a formula
   left open), **When** the teacher saves it, **Then** it is kept as a draft that says what it
   lacks, and no exam may carry it until it is complete.
3. **US33-AS3** — **Given** a picture of any size, **When** the teacher cuts it, chooses its width
   and describes it, **Then** only the cut is stored, on white, and the student sees it at that
   width with that description.
4. **US33-AS4** — **Given** an exam with questions of the bank and of the teacher, **When** a
   student of their group takes it, **Then** both kinds are served and graded alike; from then on
   the teacher's question is not edited, but copied.
5. **US33-AS5** — **Given** a question whose options are graphs, **When** the teacher puts an
   image in each option and marks the correct one, **Then** the student of their group chooses
   among the images, and the answer is graded and shown in the results as any other.
6. **US33-AS6** — **Given** a question of the teacher in an exam already started, **When** they
   delete it, **Then** it leaves their bank, that exam still serves it and shows its results, and
   no new exam takes it.

### Edge Cases

- **An exam already started with an item retired since**: the item is graded as it was served;
  only new exams and new practice skip it (spec 006 FR-024 covers an item that no longer exists).
- **A retired item un-retired** (`"retired"` removed or `false`): it returns to circulation; the
  manifest still forbids changing its course or topic.
- **An edited difficulty equal to the calibrated value**: nothing changes.
- **The first sync after L's migration** (no bank value recorded yet): it records the bank value
  and keeps every calibrated difficulty; a bank edit made before L reaches an existing database
  only through the recalibration script's `--method bank` (plan-l.md O-IL6).
- **A moved item** (D4): the old id is retired, the new id is added to the manifest; ratings on the
  old (course, topic) stay where they are (spec 001 R15).
- **Regrouping topics (B19)** happens once, in delivery T, before V commits the id manifest;
  after that the manifest forbids topic changes (FR-011).
- **An item with no subtopic**: allowed; it simply does not appear in the per-subtopic report.
- **An answer between the deploy and the repair** (RG): an item already on its new topic meets a
  student with no row there and rates from 1000 (FR-004); the repair then leaves that row as it
  is. The repair is run right after the deploy, as T's was.
- **An unseen question imported under «Trigonometría»** (RG, IM): it is in no bank file, so the
  regroup does not move it; a template answer on it would rate the old topic again. The committee
  imports under the map's topics from now on.
- **A copied item corrected in `calculo_diferencial`** (PC): the copy follows it at the next
  generation, as an olympiad copy does; a change of topic would be refused by the manifest.
- **A source item that leaves the assignment** (PC): its published copy stays in the bank,
  retired (FR-011).
- **An 11.° course item whose topic the olympiad does not take** (O11): never copied; a topic
  never changes (FR-011), so a copy never has to leave for that reason.
- **A draft whose wrong options cannot all be told apart** (BR): fewer than three distinct
  distractors — the item is not drafted and is counted; the script never pads with a random number.
- **A draft imported, then the script run again** (BR): the script rewrites only its own files in
  `items/drafts/`; the imported question keeps its id (from its reviewed statement and options).

## Requirements *(mandatory)*

### Functional Requirements

Delivery VA — the practice and courses screens as in the sketch:

- **FR-159** [CHANGE]: The route step bar of FR-135 shall be one compact row: a «Volver a la ruta»
  button (an arrow, named for screen readers), the step's title, and five dots with the student's
  last five answers of this practice (right, wrong or not yet) and how many of them are right
  («1 de 4 aciertos»); a completed step shows its completed line in place of the dots. The step's
  unit, its answers and right answers, and how it is completed stay in the bar for screen readers.
- **FR-160** [CHANGE]: In «Materias», a course with a route (FR-094) shall have one main button,
  «Continuar mi ruta» («Empezar mi ruta» before its diagnostic), which enters the course as FR-138
  does, and, once the diagnostic is done, «Practicar libre» as a link beside it, which starts the
  course's free practice. When the student has a route course, the screen's intro says «Toca
  «Continuar mi ruta» para seguir donde ibas.». The tabs are «Mis materias», «Explorar» and «Código».
- **FR-161** [CHANGE]: The practice question card shall hold only the statement and its figure: no
  timer, difficulty stars, topic chip or tags. After a wrong answer whose correct option is known
  (spec 001 FR-014), the answer card shall say «Era la …» and «Tu respuesta fue la …» in the
  card's neutral tone, with the topic's rating line as before; below it «Siguiente pregunta» is the
  main button and «¿Por qué? Pregúntale a KatIA» comes after it.

Delivery UY — signing in, signing up and the lessons with the design rules:

- **FR-155** [CHANGE]: The sign-in, sign-up, change-password and display-name screens shall use one
  accent, the brand's violet #6C63FF with its light tone, and its strong tone #5B52E6 behind white
  text (the main button, the chosen language); no turquoise shall remain there; their small grey
  text shall read at 4.5:1 or more in the dark and the light theme.
- **FR-156** [CHANGE]: Those screens and the lessons shall use the student app's type scale (FR-151):
  12, 14, 16, 20, 24 and 30 px, 40 px for a page's title, and 8 or 10 px for the pixel font. A label
  drawn inside a lesson's picture keeps its size, which follows the picture.
- **FR-157** [CHANGE]: Those screens shall carry the line icons of FR-152 in place of emojis (the
  fields, the role and level cards, the teacher notice); every button and field there shall be at
  least 44 px tall at any width, and the main button's text shall carry no arrow.
- **FR-158** [CHANGE]: The lessons (the entry lessons, levels two to four and the eleven-block
  lessons) shall use the brand's violet in place of turquoise; a lesson's title shall be at most
  40 px and its section titles at most 30 px. The five zone colours of the eleven-block lessons
  (explore, build, trap, work, close) keep their code.

Delivery VB — the route on the phone as in the sketch:

- **FR-162** [CHANGE]: On a phone, the route's course bar shall stay at the top of the screen while
  the map scrolls, with the back button, the course's name and its progress («3 de 10 pasos» and a
  thin bar); «Continuar mi ruta» (FR-146) shall be the route's main button, in the strong violet with
  white text, over a band that fades the map behind it, and the map shall leave room at its end so
  its last step can be scrolled clear of the button.
- **FR-163** [CHANGE]: A locked step of the route shall not say under its label that it opens when the
  step before is finished (the lock says it, and the route's note says it once); tapping it shall not
  open the step (FR-117) but a sheet that names the step before it in its unit («Se abre cuando
  completes «…».») and offers to go to the student's current step.

Delivery VC — the route's main button opens the current step:

- **FR-164** [CHANGE]: «Continuar mi ruta» (FR-146) shall take the student to the current step and
  open it as a tap on it does: the step's sheet for a subtopic, the lesson for a lesson step.

Delivery VD — the route opens on the next step:

- **FR-165** [CHANGE]: The 10.° and 11.° route shall open at its top (no longer scrolled to the
  current step, FR-143), where a «Tu siguiente paso» panel names the current step's unit, its title
  and its objective, with one button, «Empezar», that opens the step as a tap on it does (FR-164).
  On a phone the panel goes above the index of units; on a screen 1280 px wide or more it stays in a
  column to the right of the map. A teacher's preview and a route with no current step show no panel.
- **FR-166** [CHANGE]: Under it, «Lo que sigue en la unidad N» shall list the next two steps of the
  current step's unit, each with its number, its title, its objective, its number of questions (a
  subtopic) and, when it is locked, «Se abre al terminar el paso N»; a row opens what its node opens.
  The route's note that steps open in order goes (each step says it), a locked node's accessible name
  says which step opens it, and «Ver el mapa» takes the student to the current step on the map.
- **FR-167** [CHANGE]: «Continuar mi ruta» (FR-146, FR-162) shall show only while the panel's
  «Empezar» is out of view, so the screen carries one main button.
- **FR-168** [NEW]: A «Fichas (N)» button in the panel shall open a sheet with the lessons and cards
  of the current step's unit, in the route's order; a lesson whose step is locked shall show a lock
  and «Lección del paso N · se abre al llegar a ese paso» and shall not open. The course's «Fichas de
  repaso» list shall show such a lesson with a lock and «Se abre al llegar a su paso», and not open it.
- **FR-169** [CHANGE]: A lesson the server refuses because its step is locked (FR-118) shall say
  «Esta lección todavía tiene candado» with a button back to the route, not that the connection
  failed, and shall not retry.

Delivery VF — entry lessons open with three questions and read in parts:

- **FR-178** [NEW]: An entry lesson of «Trigonometría y Geometría Analítica» or «Precálculo y
  cálculo» shall carry three opening questions, kept in
  `Implementacion/fichas_10_11/preguntas_iniciales.json`: a statement, two to four different
  options, the right one and the reason, checked when the API starts (a bad file stops it and fails
  CI). They are not rated, so the lesson's response carries them whole. A student opening the
  lesson shall answer them one at a time, with the options in another order on each attempt (so the
  right letter cannot be learnt), see after each whether it was right, the right option and its
  reason, and may go straight to the lesson instead. A lesson without them, and a teacher's view,
  open on the reading as before.
- **FR-179** [NEW]: A student who gets the three right shall be offered «Saltar la lectura», which
  marks the lesson read (FR-097) and returns to the route, beside «Leer la lección de todos modos»;
  with one wrong or more, «Leer la lección». The choice to skip can be switched off in one place.
- **FR-180** [CHANGE]: An entry lesson with more than one section shall be read one section at a
  time, with «Parte N de M» and a bar above, «Siguiente parte» and «Parte anterior»; its heading and
  introduction go with the first part, and «Terminé la lección» (FR-097) shows on the last.

Delivery UX — the student app with the design rules:

- **FR-150** [CHANGE]: The student app (its shell, courses, entry, league, card and stats screens)
  shall use one accent, the brand's violet #6C63FF with its light tone and its strong tone #5B52E6
  behind white text; no turquoise shall remain as an accent there; its small grey text shall read
  at 4.5:1 or more. The shared button takes the strong violet everywhere.
- **FR-151** [CHANGE]: The student app's text shall use one type scale: 12, 14, 16, 20, 24 and 30 px,
  40 px only for big figures, and 8 or 10 px for the pixel font (its game details).
- **FR-152** [CHANGE]: The student navigation (side menu and the phone's bottom bar) shall carry one
  set of line icons that take the text's colour, not emojis; no pictographic emoji shall remain in
  the student screens (theme and language switches, course entry, results, league, ranking, empty
  states): each takes an icon of that set or plain text.
- **FR-153** [CHANGE]: The student menu's links and switches, the courses tabs and the cards'
  buttons shall be at least 44 px tall.
- **FR-154** [CHANGE]: The text of the student app's buttons and links shall carry no decorative
  arrow, and its small labels shall be in sentence case, not capitals; an arrow that shows a change
  of value (as an ELO before and after) stays.

Delivery UR — the route as in the sketch:

- **FR-145** [CHANGE]: The route map shall use the one brand accent (violet #6C63FF and its light
  tone); the travelled stretch of the trail shall be a solid line in that violet and the stretch
  still to walk a dotted one; the primary button of a step's sheet shall be violet with white text.
  The map's small text (labels, step numbers, «¡Aquí!») shall read at 4.5:1 or more on its surface,
  and the sheet's buttons shall be at least 44 px tall.
- **FR-146** [NEW]: While the route has a current step, a «Continuar mi ruta» button shall stay at
  the bottom of the screen (above the phone's bottom bar) and take the student to the current step,
  moving focus to it; with no current step the button shall not show.
- **FR-147** [NEW]: The route shall show an index of its units, always in view on a wide screen
  and as a row above the map on a phone; the current step's unit shall be marked, each entry shall
  be named by its unit's number and title, and choosing one shall take the student to its banner.
- **FR-148** [CHANGE]: On a screen 1100 px wide or more, the sheet of a step opened from the trail
  shall open beside the map, at the step's height, without covering the map; on a narrower screen,
  or with no room beside the map, it shall open as before.
- **FR-149** [CHANGE]: The button that opens KatIA's chat from the course's drawer shall carry her
  simplified icon (the white cat on the brand's violet square), not her picture.

Delivery UE — the route and lessons in class:

- **FR-143** [CHANGE]: The 10.° and 11.° route shall open scrolled to the student's current step; a
  locked step shall say that it opens when the step before is finished (on a tap since FR-163); the map's
  «back» shall go to the courses screen for a course with a route.
- **FR-144** [CHANGE]: While a lesson is marked read its buttons shall wait; if the mark fails, the
  screen shall say so and stay on the lesson, so the route's step is never left pending unsaid.

Delivery UC — the screens before class:

- **FR-135** [CHANGE]: While a practice session is on a subtopic step of the route (FR-094,
  FR-095), the practice screen shall name the step and its unit, show the step's answers and right
  answers as its sheet does, with how it is completed, and offer «Volver a la ruta», which opens
  the route without closing the session (FR-159 sets the bar's layout); «Cambiar materia» is not
  offered there. When the step
  becomes completed during that practice, the screen shall say «¡Paso completado!» and offer the
  next step of the route that is neither completed nor blocked (a lesson opens its screen, a
  subtopic starts its practice) and to keep practising the step. The state is the server's
  (FR-117, FR-128); the screen asks the route again after each answer.
- **FR-136** [CHANGE]: The practice session's course, topic and subtopic shall survive a reload
  of the page in the same tab, so the practice resumes with a new question and the menu keeps
  «Mapa»; signing out, or another account signing in, clears them with the rest of the session.
- **FR-137** [CHANGE]: At a phone's width, while a course is open, the bottom bar shall carry
  «Mapa», which opens that course's map, in place of «Liga», which stays in the menu.
- **FR-138** [CHANGE]: Entering a course whose map has a route (FR-094) with its diagnostic done
  shall open the route. The diagnostic's result, with the choice between practice and the map, is
  shown when the diagnostic has just been taken; a course without a route keeps that screen.

**What already holds (A)**

- **FR-001** [AS-IS]: When CI validates the bank, the system shall fail on a missing required
  field, a key outside the options, fewer than two options, a duplicate id across files, prose
  between two `$`, a control character from a single-backslash LaTeX command (AGENTS R5), a
  newline that cuts a formula, an empty or non-text topic, an id that is not non-empty text, tags
  that are not a list of non-empty text, an image that does not exist, or a file whose course is
  missing from the course catalogue (amended by delivery C: the repositories' course maps became
  the catalogue, FR-020).
- **FR-002** [AS-IS]: The bank shall offer no item the same answer twice, and copies of one
  question shall share the key.
- **FR-003** [AS-IS]: If a bank sync fails on SQLite, then the system shall roll it back and release
  the database.
- **FR-004** [AS-IS]: When an id appears in two bank files, both engines shall keep the item of the
  last file read.
- **FR-005** [AS-IS]: When only a course map changes, the next start shall resync the bank, as
  spec 002 FR-016 defines.
- **FR-006** [AS-IS]: The system shall load the display calibrator once per process and return the
  raw probability when no model exists.
- **FR-007** [AS-IS]: The repositories shall offer no item loader or item-difficulty update besides
  the bank sync, the answer transaction and the audited recalibration (FR-032; amended by
  delivery L), and the admin's import of unseen questions, which only inserts new ones (FR-053;
  amended by delivery IM).

**Topics and subtopics (T)**

- **FR-040** [CHANGE]: The system shall key ratings by an item's `topic` only; an item may carry an
  optional `subtopic` (text), stored in an additive `items.subtopic` column on both engines, which
  shall never key a rating (B19).
- **FR-041** [CHANGE]: The DIAN and EPA8 banks shall be regrouped once so that `topic` is the coarse
  topic — the text before « — » (EPA8) or « - » (DIAN) — and `subtopic` the rest; the regrouping
  shall land before the id manifest is committed (FR-011) (B19).
- **FR-042** [CHANGE]: The system shall offer a study report of a student's results per subtopic,
  across courses (B19).
- **FR-043** [CHANGE]: When a topic has fewer than 5 items, the validator shall warn, naming the
  topic, without failing (B19).

**Validator rules (V)**

- **FR-010** [CHANGE]: If an item's difficulty is not an integer between 400 and 2000 inclusive,
  then the validator shall fail; AGENTS § Item bank shall state that range (D1).
- **FR-011** [CHANGE]: If an id in the committed id manifest (`items/id_manifest.json`, outside
  `items/bank/`) appears in the bank with another course or topic, then the validator shall fail
  naming the id and both values; a new id shall be added to the manifest by a script, never by
  hand (D4, N1). The one exception is a regroup recorded by a spec amendment (FR-066 … FR-068).
- **FR-012** [CHANGE]: The «Banco de preguntas» CI job shall run `build_epa8_bank.py --check` and
  fail when the EPA8 bank differs from its generator's output (D6).

**One catalogue (C)**

- **FR-020** [CHANGE]: The system shall keep the block and name of every course in one catalogue
  module, read by both repositories and the validator; neither repository shall hold its own copy
  (D5).
- **FR-021** [CHANGE]: The system shall derive a semillero course's block and grade from its file
  name, and the validator shall fail on a course with no explicit name (D5).

**An item's life (L)**

- **FR-030** [CHANGE]: When a bank item carries `"retired": true`, the sync shall record when it was
  retired in an additive column, and practice, new exams and PvP shall not serve it; the system
  shall never delete an item row (D2).
- **FR-031** [CHANGE]: When an item's difficulty in the bank differs from the bank value last
  synced, the sync shall set the item's difficulty to the bank value; while the bank value is
  unchanged, the sync shall keep the calibrated difficulty (D3).
- **FR-032** [CHANGE]: The system shall offer a recalibration script that prints counts by default,
  writes only with `--apply`, and records every change with the item, the previous and new
  difficulty, the source and the time in an additive database table on both engines, not a log
  file (D3, N2).
- **FR-033** [CHANGE]: When a retired item's mark is removed (or set to `false`), the sync shall
  clear its retirement and serve it again; the manifest keeps it bound to its course and topic
  (D2, N3).
- **FR-034** [CHANGE]: The system shall offer a repair that counts, and with `--apply` retires, the
  items stored in the database that no bank file carries (B8; plan-l.md O-IL4, approved by the
  owner on 2026-10-27).

**Items reserved for templates (R)**

- **FR-035** [CHANGE]: When a bank item carries `"reserved": true`, the sync shall record when it
  was reserved in an additive column, and the system shall serve it only through a teacher's
  template — never in practice, the diagnostic, a standard exam, PvP, the course map or the block
  counts; a teacher building a template shall see and choose it. Removed or `false`, the mark
  shall be cleared and the item served everywhere again.
- **FR-036** [CHANGE]: The validator shall require `reserved`, when present, to be a JSON boolean,
  and shall not count a reserved item toward a topic's small-topic warning (FR-043): it is never
  practised.

**Olympiad courses (O)**

- **FR-037** [CHANGE]: The catalogue shall know one olympiad course per grade 6–11, `olimpiada_<g>`
  in `items/bank/semillero/`, block Semillero, grade g, named «Olimpiada <g>.°»; it shall be in the
  catalogue of a semillero student of grade g only (spec 001 FR-028k).
- **FR-038** [CHANGE]: An olympiad course's bank shall hold, each under its own id `OLI<g>-<source
  id>` and with the source's statement, options, answer, difficulty, topic, subtopic, tags and
  image, every item of the Semillero courses of grade g and of its Colegio courses — 6–7 Aritmética
  básica; 8 Álgebra básica and Evaluar para Avanzar 8.°; 9 Álgebra básica; 10–11 Trigonometría and
  Álgebra básica — except reserved ones, a retired source being copied retired; then the course's
  own items from `items/source/olimpiada/olimpiada_<g>.json`, whose ids carry its prefix.
- **FR-039** [CHANGE]: The olympiad banks shall be the output of `scripts/build_olympiad_bank.py`,
  whose `--check` CI runs and which fails on any byte of difference; an id the manifest binds to an
  olympiad course and the composition no longer yields shall stay in its bank, retired (FR-011).

**Drafts for the committee (BR)**

- **FR-056** [CHANGE]: `scripts/draft_olympiad_items.py` shall draft, from the extracted grade-8
  textbooks in `items/source/` (Caminos del Saber, Hipertexto), each item whose answer is one and
  checkable — a number (`numerico`), an equation with one solution (`ecuacion`), an expression
  (`simbolico`) — and that has no open doubt of the extraction (`verificar`), needs no figure or
  context the draft lacks, asks to fill no boxes, writes no options, asks for nothing open, writes
  no price with `$` and is not too long for an option; the draft is a question in the import format
  (FR-050): grade 8, the topic of the book's unit among those the olympiad course already has, the
  book's section as subtopic, the statement with its formulas in LaTeX, the answer as the correct
  option, the book's difficulty brought into 400–2000 (FR-010), with its source (book, item, page)
  and the notes of what to review.
- **FR-057** [CHANGE]: Each draft shall carry three wrong options, each the result of one named
  error applied once to the computation or to the answer (a sign changed, an exponent forgotten, a
  term left out, a term moved across without changing its sign…), none equal or equivalent to the
  correct option nor to another, of the correct option's kind (an integer for an integer, a
  terminating decimal for a decimal, never a negative measure); the errors and the options' order
  shall depend only on the source item; an item with fewer than three shall not be drafted.
- **FR-058** [CHANGE]: The script shall write one file per book and unit, of at most 1,500
  questions, into `items/drafts/olimpiada_8/` (or the folder it is given), every question marked
  `"borrador": true`, removing its own files of an earlier run, and shall print the drafts per book
  and the items left out per reason; it shall read only the extracted books and write nothing else.
- **FR-059** [CHANGE]: The import (FR-051) shall refuse a question that carries `borrador`, whatever
  its value, naming the mark, so no draft is stored until the committee has reviewed it and removed
  the mark.

**Saber 11 (S11)**

- **FR-060** [CHANGE]: The Saber 11 generator shall refuse a source question — naming its batch,
  position and reason — whose grade is not 11, whose topic is not one of `Estadística`,
  `Geometría`, `Álgebra y cálculo`, whose subtopic is not in that category's closed list or whose
  `generico` does not match the list, which has not exactly 4 distinct options or whose correct
  option is not one of them, whose difficulty breaks FR-010, whose text holds a control character
  or an unpaired `$`, whose competence is not `interpretacion`, `formulacion`, `argumentacion`,
  whose context is not `personal`, `laboral`, `comunitario`, `matematico`, which has no source,
  or whose image is not in the batch's `img/`.
- **FR-061** [CHANGE]: A question's id shall be `S11-` and a hash of its topic, statement and
  options; the same question twice shall be an error after its first occurrence; an id the
  manifest binds to the course that no batch yields any more shall stay in the bank, retired, as it
  was (FR-011).
- **FR-062** [CHANGE]: A question in the bank shall carry its id, statement, difficulty, topic,
  subtopic, options, correct option and three readable tags — its competence, its context and
  whether its content is generic — and, when it has an image, `image_url` to its WebP of at most
  1600 px a side under `items/assets/saber11/` (constitution D6); its source, group and grade shall
  stay in the batch.
- **FR-063** [CHANGE]: A question carrying `duda` shall not enter the bank; the generator shall
  list it with its doubt and shall not count it as an error.
- **FR-064** [CHANGE]: `build_saber11_bank.py --check` shall fail when the bank is not, byte for
  byte, what the generator writes, or an image it names is missing, and CI shall run it; with no
  batch, no bank and no published id it shall succeed with nothing to check.
- **FR-065** [CHANGE]: The course catalogue shall name `saber11_matematicas` «Saber 11 —
  Matemáticas» in the Colegio block once its bank holds the first batch (FR-020: no catalogue entry
  without a bank file).

**The 10.° course regrouped (RG)**

- **FR-066** [CHANGE]: `items/topic_regroups.json` shall record each regroup — the topic its items
  leave, its courses, the topics they go to and each id's new topic — and the validator shall fail
  on a regroup with any of these missing, an id sent to a topic not in its list or to the one it
  leaves, or an id in two regroups.
- **FR-067** [CHANGE]: `update_id_manifest.py` shall move an entry listed in a regroup, still on
  the old topic in one of its courses, to its recorded topic; nothing else in an entry changes.
- **FR-068** [CHANGE]: `update_id_manifest.py --against BASE` shall accept a changed entry only when
  it is its recorded regroup — same course, one of the regroup's, from the old topic to the recorded
  one — and shall fail as before on any other change or removal (FR-011).
- **FR-069** [CHANGE]: A repair shall copy each stored rating on a regrouped topic to every topic
  of its regroup — the same rating and RD (within 30–350), approximate, the old key as provenance —
  except where the student already has that row, which it never touches; it shall archive the old
  row with the new topics and remove it from the live store; it shall count by default, write only
  with `--apply`, never touch attempts, and find nothing a second time. Both engines.
- **FR-070** [CHANGE]: Every item of `trigonometria` shall carry a topic and subtopic of the 10.°
  map's closed lists (Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md § 5), checked by the validator;
  the catalogue shall name the course «Trigonometría y Geometría Analítica»; and the institutions'
  report shall read its function and identity topics as variational thinking, its angles as
  metric and the rest as spatial.

**The 11.° course (PC)**

- **FR-071** [CHANGE]: The course catalogue shall name `precalculo_calculo` «Precálculo y cálculo»
  in the Colegio block; `calculo_diferencial` shall keep its items, its topic and its block.
- **FR-072** [CHANGE]: `items/bank/precalculo_calculo.json` shall be what
  `build_precalculo_bank.py` writes: a copy `PC11-<id>` of each `calculo_diferencial` item the
  assignment gives to grade 11 — its statement, options, answer, difficulty and image, the
  assigned topic and subtopic with the planner's decisions, retired when its source is, never one
  that is reserved — then each grade-11 question of `items/source/mapa_10_11/nuevos/` without
  `duda`, with id `PC11-` and a hash of its topic, statement and options, its demand as a tag and
  its image as WebP. A published id no source yields stays, retired. The generator shall refuse —
  naming the file and position, or the assignment row — a question with an unknown field, without
  four distinct options, whose answer is not one of them, whose difficulty breaks FR-010, whose
  demand or image is unknown, or a repeated one, and an assigned id the source lacks; a question
  with `duda` it shall list and leave out. `--check` shall fail when the bank is not, byte for
  byte, its output, or an image it names is missing, and CI shall run it.
- **FR-073** [CHANGE]: Every item of `precalculo_calculo` shall carry a topic and subtopic of the
  11.° map's closed lists (Implementacion/MALLAS_10_11_BRECHAS_Y_MAPA.md § 5), checked by the
  generator and the validator.
- **FR-074** [CHANGE]: The institutions' report shall read the five topics of the 11.° map as
  variational thinking.

**Olimpiada 11.° and the 11.° course (O11)**

- **FR-075** [CHANGE]: Olimpiada 11.° shall also take «Precálculo y cálculo» (FR-038), copying
  only its items on «Números reales y desigualdades» and «Funciones»; every other Colegio course
  of an olympiad grade shall lend all its topics, as before.

**The 10.° course's bank (TG)**

- **FR-076** [CHANGE]: `items/bank/trigonometria.json` shall be what `build_trigonometria_bank.py`
  writes: first the items of `items/source/mapa_10_11/trigonometria_base.json`, as written, then
  the course's new questions (FR-077), then each published id no source yields, retired. A base
  item without an id, with a `TG10-` id or with a repeated one shall stop the build. `--check`
  shall fail when the bank is not, byte for byte, its output, or an image it names is missing, and
  CI shall run it.
- **FR-077** [CHANGE]: Each grade-10 question of `items/source/mapa_10_11/nuevos/` shall enter
  `trigonometria` as each grade-11 one enters `precalculo_calculo` (FR-072) — checked, with id
  `TG10-` and a hash of its topic, statement and options, its demand as a tag, its image as WebP
  under `items/assets/trigonometria/`, and listed and left out while it carries a non-empty `duda`.
- **FR-078** [CHANGE]: Every new 10.° question shall be on the 10.° map (FR-070), and Olimpiada
  10.° and 11.° shall copy it as they copy the rest of the course (FR-038).

**The olympiad's practice questions (OP)**

- **FR-079** [CHANGE]: Each question of `items/source/olimpiada_semillero/olimpiada_<g>_<tema>_<nn>.json`
  (g 10 or 11; encargo 04) without a non-empty `duda` shall enter `olimpiada_<g>` after the course's
  own items (FR-038), not reserved, with id `OLI<g>-PR-` and a hash of its topic, statement and
  options, its statement, options, answer, difficulty, topic and subtopic, and its image as WebP
  under `items/assets/olimpiada/`; its solution, named errors and source stay in the source. The
  generator shall refuse — naming the file and position — a question with an unknown field, of
  another grade or topic than its file, without four distinct options, whose answer is not one of
  them, whose difficulty breaks FR-010, whose image is unknown, or a repeated one, and a file not
  named like a batch; a question with `duda` it shall list and leave out. `--check` shall fail when
  an image a bank names is missing.
- **FR-080** [CHANGE]: Every practice question shall carry one of encargo 04's five topics and a
  subtopic of its closed list, and the institutions' report shall read each topic as a thinking.
- **FR-081** [CHANGE]: A published practice id no batch yields shall stay in its olympiad bank,
  retired, as the bank last held it (FR-011); one the bank does not hold either shall stop the
  build.

**Rate of change, the content map's first cycle (RC)**

- **FR-082** [CHANGE]: In `trigonometria`, «modelación de fenómenos periódicos» shall hold at
  least 8 live items and «razón de cambio» at least 7; in `precalculo_calculo`, «tasa media e
  instantánea» at least 8 and «gráfica a partir de la derivada» at least 7 (the map's goals). Each
  of the four shall hold at least two live items of difficulty ≥ 1100, and of its new questions
  (`TG10-` or `PC11-` with a demand tag) at most half shall be «Rutina».

**Exponential functions and sequences, the content map's second cycle (EL)**

- **FR-083** [CHANGE]: In `precalculo_calculo`, «exponencial y logarítmica» and «sucesiones y
  aproximación» shall each hold at least 6 live items (the map's goals), at least three of
  difficulty ≥ 1100, every one a new question (`PC11-` with a demand tag), at most half «Rutina».

**Polar coordinates and error and precision, the content map's third cycle (PE)**

- **FR-084** [CHANGE]: In `precalculo_calculo`, «coordenadas polares» and «error y precisión» shall
  each hold at least 6 live items (the map's goals), at least three of difficulty ≥ 1100, every one
  a new question (`PC11-` with a demand tag), at most half «Rutina»; and every other subtopic of
  «Funciones» and «Límites y continuidad» shall hold at least one live item of difficulty ≥ 1100.

**Content cards of the 10.° and 11.° map (FC)**

- **FR-085** [CHANGE]: Each file `Implementacion/fichas_10_11/<id>_<slug>.md` other than the README
  shall be a card: first line `# <id> · <title>` with a map id (`T10.xx`, `C11.xx`) matching the
  file name, «Para qué», «Antes de empezar», the sections «La idea», «Ejemplo resuelto» and
  «Error típico: <title>» opening with its catalogue tag and an example of the error, and «Para
  practicar» naming a course, topic and subtopic on the map's closed lists; at most one card per
  subtopic. CI shall fail on a card that breaks any of these or whose tag is not in
  `catalogo_errores_10_11.json`.
- **FR-086** [CHANGE]: The course map shall list, on the first node of each topic, the cards of the
  subtopics the course has live items of (id, title, subtopic), and the student's map screen shall
  show them under the trail, grouped by topic, each opening the card's screen.
- **FR-087** [CHANGE]: `GET /api/student/fichas/{course_id}/{ficha_id}` shall serve a card's
  sections to whoever may open the course's map (spec 003 FR-010, FR-011), 403 to anyone else and
  404 when the course has no live item of the card's subtopic; it shall store nothing and send
  neither the error's catalogue tag nor a map id cited in the text.
- **FR-088** [CHANGE]: A practice item whose topic and subtopic have a card shall carry its id,
  title and subtopic, and after a wrong answer the practice screen shall offer «Repasa la ficha»,
  opening the card in place.

**Entry lessons without a rating (LE)**

- **FR-090** [CHANGE]: A file of `Implementacion/fichas_10_11/` whose opening says «**Va en:**
  «Curso» → Tema» shall be an entry lesson, not a card: first line `# <id> · <title>` with a map
  id matching the file name, «Para qué», «Antes de empezar», «Va en» naming a course and a topic on
  the map's closed lists, and at least one section `## <title>`, read in order. FR-085's checks
  shall skip it. CI shall fail on a lesson that breaks any of these or names a catalogue tag other
  than in parentheses.
- **FR-091** [CHANGE]: The course map shall list a topic's entry lessons first among the cards of
  FR-086 when the course has live items of that topic, each marked `kind: "lesson"` with an empty
  subtopic (cards carry `kind: "ficha"`), and the map screen shall mark them «Lección de entrada» and
  open the lesson's screen. A lesson offers nothing in practice.
- **FR-092** [CHANGE]: `GET /api/student/lecciones/{course_id}/{lesson_id}` shall serve a lesson's
  header, intro and sections to whoever may open the course's map, 403 to anyone else and 404 when
  the course has no live item of its topic; it shall store nothing and send neither a catalogue tag
  nor a map id cited in the text. A card's or lesson's Markdown table shall reach the screen as a
  table block (header and rows).

**The route of the 10.° and 11.° map (RM)**

- **FR-093** [CHANGE]: The route of a mapped course shall be read from
  `Implementacion/MAPA_CONTENIDO_10_11.md` § 3: each table row of the course's section is a step,
  in the document's order, under the unit (`**N<k> · <title>**`) above it — a subtopic row names
  a subtopic of the course's closed lists; an «Apartado» row is an entry lesson. CI shall fail
  when a subtopic of the closed lists is missing from the route, appears twice, or a row names
  one that is not on them, or a prerequisite names no step of the map.
- **FR-094** [CHANGE]: The course map of `trigonometria` and `precalculo_calculo` shall carry the
  route: per step, its kind, unit, topic, subtopic (empty for a lesson), title, objective without
  DBA notes or map ids, the titles of its prerequisite steps, the student's valid answers and
  right answers of it, its card or its lesson, and its state — `completed`, `current` (the first
  step not completed) or `available`, or `blocked` as FR-117 says (amended by delivery EU; before
  it, never `blocked`). A subtopic step is completed with at least
  5 valid answers and at least 70 % right, or as FR-128 says (amended by delivery VE); a lesson step when the student marked it read (FR-097). Only
  subtopics with live items and lessons of topics with live items are steps. A teacher's or
  admin's preview carries the route with every step available. Any other course carries no route.
- **FR-095** [CHANGE]: Practice shall accept a subtopic beside the topic: the pool narrows to the
  topic's items of that subtopic while it has any; the selection rating and the rated topic stay
  the topic's (spec 001 FR-029a).
- **FR-096** [CHANGE]: The map screen shall draw a course's route on the trail, with a banner per
  unit and the topic nodes as the optional practice below; a subtopic step opens a sheet with its
  objective, prerequisites, answers, «Practicar» and, when it has one, «Leer la ficha»; a lesson
  step opens the lesson. «¡Aquí!» goes in the current step's label.
- **FR-097** [CHANGE]: `POST /api/student/lecciones/{course_id}/{lesson_id}/leida` shall record
  that the student read an entry lesson (lesson progress `completed`, idempotent, no rating), 403
  to a teacher's or admin's preview and to anyone who may not open the map, 404 as FR-092; the
  lesson screen shall send it from «Terminé la lección» and «Practicar» at its end. Opening the
  lesson still stores nothing (FR-092).

**The Semillero courses of 10.° and 11.° (SM)**

- **FR-098** [CHANGE]: Each file `items/source/semillero_10_11/<subject>_semillero_<g>_<nn>.json`
  (g = 10, 11) shall hold new questions of the course its name gives, each with a topic and subtopic
  on that course's closed lists (`src/domain/bank/semillero_10_11.py`), a statement, four distinct
  options, a key among them, an integer difficulty (FR-010), a demand (rutina, interpretacion,
  modelacion, argumentacion), the three wrong options as keys of `distractores` each naming a
  different error, a solution of at least 30 characters and a source; a question breaking any of
  these stops the generator, naming it by file and position, and one carrying `duda` waits outside
  the bank.
- **FR-099** [CHANGE]: Each Semillero bank of 10.° and 11.° shall be `scripts/build_semillero_bank.py`'s
  output: its items whose id is not `SEM<g>-` first, as written; then each new question of its
  sources, in file-name order, with id `SEM<g>-<hash of topic, statement and options>`, its topic,
  subtopic and demand as a readable tag, and without its solution, named errors or source; then
  each published `SEM<g>-` id no source yields any more, retired, as the bank last held it
  (FR-011). CI shall run `--check`, which fails on any byte of difference.
- **FR-100** [CHANGE]: Each of the twelve courses shall have at least 12 live new questions; among
  them each difficulty band (< 900, 900–1199, ≥ 1200) at least a fifth, «interpretacion» and
  «argumentacion» at least 20 % each, «modelacion» at least 10 % and «rutina» at most half; and each
  topic of its closed list at least five live items.
- **FR-101** [CHANGE]: No new question shall repeat (statement compared without accents, case,
  spaces or `$`) another new question, an item of any bank, or a question of any source — the
  olympiad's own practice questions included.

- **FR-113** [CHANGE]: Geometría Semillero 10.° and 11.° shall end, after their new questions, with
  a copy of every item of `trigonometria` whose topic is «Triángulos oblicuángulos» or «Geometría
  analítica y cónicas» and that is not reserved, with id `SEM<g>-<source id>`, the source's
  statement, answer, difficulty, topic, subtopic, tags and image, retired when the source is
  (`BORROWED` in `src/domain/bank/semillero_10_11.py`); an olympiad course shall not copy a
  Semillero copy whose source item it already copies.

**Entry lessons for every topic (EN)**

- **FR-102** [CHANGE]: Each topic of the closed lists of `trigonometria`, `precalculo_calculo`,
  `estadistica_10` and `estadistica_11` shall have exactly one entry lesson (FR-090) whose «Va en»
  names it, and § 3 of its map (`MAPA_CONTENIDO_10_11.md`, or `MAPA_ESTADISTICA_10_11.md` for the
  statistics courses since delivery EE) shall carry an «Apartado» step for each lesson, and none
  without one, right before the topic's first subtopic step. CI shall fail otherwise.

**Unseen questions imported by the admin (IM)**

- **FR-050** [CHANGE]: The system shall let the admin import a JSON file — a list of questions, or
  an object whose `items` is that list — with the image files it names; each question shall go to
  the olympiad course of its grade (FR-037), reserved (FR-035), with its topic, optional subtopic,
  statement, options, correct option and difficulty, under an id derived from its grade, statement
  and options.
- **FR-051** [CHANGE]: The system shall refuse a question whose grade is not 6–11, whose topic or
  statement is missing, which has fewer than 2 or more than 6 options or a repeated one, whose
  correct option is not one of its options verbatim, whose difficulty is not an integer in
  400–2000 (FR-010), whose subtopic is not text, or whose image is not a PNG, JPG, WebP or GIF
  that was sent and can be read — naming the question by its position and the reason.
- **FR-052** [CHANGE]: The review shall store nothing and shall answer, per question, whether it is
  new, already imported (its id is stored) or in error, with the counts and the images no question
  names; a question repeated in the file shall be an error after its first occurrence.
- **FR-053** [CHANGE]: When the admin imports a file with no error, the system shall store its new
  questions in one transaction, recording when and by which admin, and shall answer how many were
  stored; with any error it shall store nothing; a question already stored shall be left as it is.
- **FR-054** [CHANGE]: An imported question's image shall be stored in the database as WebP, at
  most 1600 px on its longer side (constitution D6), under a token derived from its content, and
  served by that token to anyone who has it, like the bank's images.
- **FR-055** [CHANGE]: The admin shall list the imported questions — course, topic, statement,
  difficulty, image, whether retired — never their correct option, and shall retire one or serve it
  again (FR-030's meaning); a bank item cannot be retired this way, and the orphan repair (FR-034)
  shall not retire an imported question.

**A teacher's own bank (MB)**

- **FR-170** [CHANGE]: The system shall let a teacher keep questions of their own for the courses
  of their groups, each with a topic of that course, a statement and two to six options in LaTeX
  and text, the correct one and a difficulty; only that teacher shall read, change or delete them,
  and no practice, diagnostic, League or other teacher's catalogue shall show them.
- **FR-171** [CHANGE]: When a teacher saves a question that lacks something an exam needs — topic,
  statement, two different options, the correct one, formulas that can be drawn — the system shall
  keep it as a draft and say what it lacks; no template shall accept a draft. A question with
  something wrong rather than missing (an unknown topic, a text too long) shall be refused.
- **FR-172** [CHANGE]: The catalogue a template is built from shall offer Oulad's bank and the
  teacher's own complete questions apart, and a template shall serve its author's questions beside
  the bank's.
- **FR-173** [CHANGE]: A teacher shall be able to put one image in a question by choosing, pasting
  or dragging it, cut it, choose its width among three and describe it; the system shall store
  only the cut, on white, as WebP of at most 1600 px (FR-054's store and address), show it at that
  width with that description, and drop it once no question shows it.
- **FR-174** [CHANGE]: A question a student has met in an exam shall not change; the teacher may
  copy it. A question an exam still carries shall not become a draft or change course.
  Deleting one shall take it out of the bank and keep the history of the exams taken (FR-030's
  meaning); the orphan repair (FR-034) shall not retire a teacher's question.
- **FR-175** [CHANGE]: While the teacher writes, the system shall show the question with the
  component the exam uses, offer buttons that write the usual formulas where the cursor is, accept
  `\sen`, `\tg`, `\arcsen` and `\arctg`, and name the first formula that cannot be drawn,
  closing it on request when a brace or a `$` is what it lacks.
- **FR-176** [CHANGE] (MC): Each option of a teacher's question shall be a text or an image, put,
  cut, described and stored as the statement's (FR-173) but with no width to choose; two options
  with the same image shall count as equal (FR-171). An option shall name only an image of the
  API's own store, and only one of that teacher's bank; any other address shall be shown as text.
  The image shall be drawn wherever the option is: the exam, the editor's view, the results, the
  printed sheet and its transcription.
- **FR-177** [CHANGE] (MD): A teacher shall be able to delete a question of theirs, met by students
  or not, unless an exam nobody has started carries it: the refusal names that exam. The exams
  already started shall keep serving it and showing its results; no other exam shall take it, and
  a duplicate of an exam shall go without it (refused when no question is left).

**The statistics courses of 10.° and 11.° (ES)**

- **FR-103** [CHANGE]: The catalogue shall hold `estadistica_10` («Estadística 10.°») and
  `estadistica_11` («Estadística 11.°»), block Colegio, with the closed topic and subtopic lists of
  `Implementacion/MAPA_ESTADISTICA_10_11.md` in `src/domain/bank/mapa_10_11.py`; every item of
  their banks shall name a topic and subtopic of those lists.
- **FR-104** [CHANGE]: Each bank shall be `scripts/build_estadistica_bank.py`'s output: the copies
  of `items/source/estadistica_10_11/copias.json` in the source banks' order, then the new
  questions of `items/source/estadistica_10_11/nuevos/*.json` in file-name order (id
  `ES<g>-<hash>`, without solution or named errors), then each published id no source yields any
  more, retired (FR-011). CI shall run `--check`, which fails on any byte of difference.
- **FR-105** [CHANGE]: Every item shall carry exactly one demand tag (rutina, interpretación,
  modelación, argumentación).
- **FR-106** [CHANGE]: Every subtopic shall have at least three live items, two of them at
  difficulty 1100 or more.
- **FR-107** [CHANGE]: A copy shall be `ES<g>-` + its source id, with the subtopic's topic and the
  source's statement, options, key, difficulty and image; the source courses keep their items.
- **FR-108** [CHANGE]: Each subtopic of both courses shall have one ficha `E10.xx`/`E11.xx` in
  `Implementacion/fichas_10_11/` (FC's format), its error in the error catalogue.
- **FR-109** [CHANGE]: Both courses shall walk a route on the trail (RM's FR-094), read from § 3 of
  `MAPA_ESTADISTICA_10_11.md`, which has the shape of the 10.°–11.° map's § 3: every subtopic of
  the closed lists once, under its unit; a prerequisite may name a step of the other course. CI
  shall fail when the route and the closed lists differ.
- **FR-110** [CHANGE]: In every subtopic at most half of the live items shall carry the routine
  demand tag.

**KatIA's picture in the entry lessons (LI)**

- **FR-111** [CHANGE]: A card's or lesson's line `![alt](/leccion/<folder>/<file>.webp)`, alone on
  its line, shall be an image block (`kind: "image"`, `src`, `alt`) drawn by the lesson's screen; a
  lesson line that starts `![` and is not one shall fail CI. Every entry lesson shall carry exactly
  one, in its opening, whose file name a prompt of `Implementacion/image-prompts/` names. A diagram
  (a file whose name has `-esquema-`, drawn from an SVG kept in `Implementacion/esquemas/` with the
  same name) may also go in any section; the screen draws it smooth and no wider than 440 px.
- **FR-112** [CHANGE]: The API shall leave out of a lesson every image block whose file is not in
  `frontend/public/`.
- **FR-117** [CHANGE]: A step of the route (FR-094) that is not completed shall be `blocked` unless
  it is the first step the course shows of its unit or the step shown before it in its unit is
  completed; the first step not completed stays `current`. A completed step stays completed. A
  preview carries every step available.
- **FR-118** [CHANGE]: For a student, `POST /api/student/next-question` with the subtopic of a
  `blocked` step, and `GET` or `POST …/leida` of `/api/student/lecciones/{course_id}/{lesson_id}`
  of a `blocked` lesson step, shall answer 403 before serving or storing anything. A course
  without a route, a teacher and an admin are not refused by it.
- **FR-119** [CHANGE]: On the map screen a `blocked` step's node shall show a lock and not open;
  each unit's banner shall open the unit's scene: its steps in the route's order, a card each
  with its title, its state and, when it has one, its picture — grey with a lock and the title of
  the step before it when `blocked` — and an open card opens what its node opens. The route's note
  says that a step opens when the one before it is done.
- **FR-120** [CHANGE]: A step's picture in its scene shall be named by its map id in
  `frontend/src/pages/Student/sceneImages.ts`: an entry lesson's KatIA picture (the one its lesson
  opens with), a subtopic's drawing of the builder's encargos 15 and 16 under
  `frontend/public/leccion/escenas-10-11/`. A step without one shows its card without a picture;
  every name the file holds is a served picture (AGENTS.md D6).
- **FR-121** [CHANGE]: A unit's scene (FR-119) shall open with the unit's KatIA picture when it has
  one, named by course and unit in `frontend/src/pages/Student/unitImages.ts`: the four units of
  each route course (both statistics courses since HE). A unit without one opens with its title.
- **FR-122** [CHANGE]: A route course's map shall open with the course's cover when it has one,
  named by course id in `frontend/src/pages/Student/unitImages.ts`: Trigonometry, Precalculus and
  both statistics courses. Every name the file holds is a served picture (AGENTS.md D6).
- **FR-123** [CHANGE]: A unit's scene (FR-119) shall open, under its picture (FR-121), with the
  unit's story when it has one, keyed by course and unit in
  `frontend/src/pages/Student/unitPortals.ts`: a title, a welcome, the scene with the unit's guide,
  KatIA's question and three «Antes de entrar» questions. Each question is checked in the page —
  «¡Correcto!» or its hint — and nothing is sent, stored or rated. Trigonometry's four units have one.
- **FR-124** [CHANGE]: When every step of a unit with a story is completed, its scene shall end
  with the unit's closing and where the story goes next.
- **FR-125** [CHANGE]: The scene of Trigonometry's six entry lessons (T10.A0, T10.R0, T10.O0,
  T10.F0, T10.I0, T10.G0) shall be told by KatIA and the unit's guides (Rodrigo, Inés, Sofie, Jan),
  keeping the history it told before.
- **FR-126** [CHANGE]: Precalculus's four units shall have a story (FR-123, FR-124), and the scene
  of its five entry lessons (C11.R0, C11.F0, C11.L0, C11.D0, C11.P0) shall be told by KatIA and the
  unit's guides (Tobías, Hanna, Martha, Lotte), keeping the history it told before; C11.R0 gains a
  scene.
- **FR-127** [CHANGE]: The eight units of both statistics courses shall have a story (FR-123,
  FR-124), and the scene of their eight entry lessons (E10.M0, E10.C0, E10.D0, E10.P0, E11.E0,
  E11.T0, E11.P0, E11.R0) shall be told by KatIA and the unit's guides (Sam, Clara, Félix, Bruno,
  Agnes, Pip, Otto, Rosa), keeping the history it told before.
- **FR-128** [CHANGE]: A subtopic step of the route (FR-094) shall also be completed when 4 of any 5
  consecutive valid answers of the student to its subtopic, in the order answered, are right,
  whatever the share of all the step's answers. A step completed stays completed (FR-117).
- **FR-129** [CHANGE]: When practice of a route step (FR-095) has no item of its subtopic left that
  the student has not seen, that is out of its in-session wait or that was not answered right in
  the session, the item served shall be none of the items of the student's last answers to that
  subtopic — the last three, or one fewer than the step's items when it has three or fewer —
  while the step has another item.
- **FR-130** [CHANGE]: Every subtopic step of the route of `trigonometria` and
  `precalculo_calculo` (FR-094) shall hold at least 8 live items of its topic and subtopic, so that
  the rotation of FR-129 always has items to choose from.
- **FR-131** [CHANGE]: The teacher of a student's group shall read, for a course with a route
  (FR-094), the student's steps in the route's order — unit, title, kind, valid answers, right
  answers and the state the student's map shows (FR-117, FR-128) — and how many are completed. A
  student not of the teacher's groups, or a course without a route, is not found.
- **FR-132** [CHANGE]: The teacher shall read, for a group of theirs whose course has a route, each
  student of the group (spec 006 FR-040: by main group or enrolment) with their completed steps
  and the title of the step they are on, and per step how many of the group completed it and how
  many are on it. A group not of the teacher, or whose course has no route, is not found; a group
  with no student lists the steps with none.
- **FR-133** [CHANGE]: The sheet of a subtopic step (FR-094) shall state both ways it is
  completed: 4 right in any 5 consecutive valid answers (FR-128) and 5 valid answers with at least
  70 % right, in each language of the screen.

**Calculus extras of 11.° (CX)**

- **FR-134** [CHANGE]: `precalculo_calculo` shall hold, live and with a demand tag, the 26 questions
  of `items/source/mapa_10_11/nuevos/calculo_extras_01.json`; and the cards C11.L3, C11.D3, C11.D4
  and C11.F6 shall explain one-sided and trigonometric limits, higher-order derivatives, implicit
  differentiation and the conversion from spherical to Cartesian coordinates.

**Entry diagnostic of 10.° and 11.° (DE)**

- **FR-139** [CHANGE]: Each of `trigonometria` and `precalculo_calculo` shall have four entry
  topics, named «Entrada: …», each with a closed list of subtopics (`ENTRY_TOPICS` in
  `src/domain/bank/mapa_10_11.py`). An item reserved for templates (FR-035) may carry an entry topic
  and one of its subtopics; any other item may not (an exception to FR-070 and FR-073, for reserved
  items only).
- **FR-140** [CHANGE]: A new question of encargo 03's template may carry `"reserved": true`, and its
  bank item shall keep the mark; any other value of `reserved` is refused.
- **FR-141** [CHANGE]: `trigonometria` and `precalculo_calculo` shall each hold, live, reserved and
  with a demand tag, the 12 questions of their grade in
  `items/source/mapa_10_11/nuevos/diagnostico_entrada_01.json`, three in each entry topic; no
  olympiad or Semillero bank copies them.
- **FR-142** [CHANGE]: In the diagnostic's text, a formula with one = shall be one group, so the
  screen never breaks its line at the =; a chain of two or more = shall be written one step per
  line, aligned on the =.

### Key Entities

- **Bank item**: one entry of `items/bank/**.json`; its course is its file name.
- **Course catalogue**: block and display name per course (C).
- **Id manifest**: the committed record of each id's course and topic (V).
- **Retired item**: a row kept for history and no longer served; it can return by removing the mark
  (L).
- **Reserved item**: an item served only through a teacher's template, for unseen test questions
  (R).
- **Olympiad course**: «Olimpiada <g>.°», one per grade, whose bank is generated from the Semillero
  bank of its grade, the Colegio courses of its grade group and its own unseen questions (O).
- **Draft** (BR): a question in the import format proposed from a textbook statement, with its
  wrong options' errors, its source and what to review, marked «borrador» until the committee
  reviews it.
- **Imported question**: an unseen question the admin imported (IM): reserved, in its grade's
  olympiad course, kept in the database only, with who imported it and when.
- **Own question** (MB): a question a teacher wrote for their exams: reserved, in a course of their
  groups, kept in the database only, read by no one else; a draft while it lacks something.
- **Subtopic**: the fine label of an item, for study reports only (T).
- **Route step** (RM): a subtopic or an entry lesson of the 10.° and 11.° map, in the map's
  order and unit, with the student's answers of it and its state; read from the map, never stored.
- **Difficulty change record**: one row per recalibration change — item, previous and new
  difficulty, source, time (L).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 items served in practice, exams or PvP that are marked retired.
- **SC-002**: 0 bank items with a non-integer difficulty or one outside 400–2000.
- **SC-003**: 1 place where a course's block and name are written.
- **SC-004**: 0 ids whose course or topic changed after entering the manifest.

## Assumptions

- Ratings are keyed by (course, topic) and never rebuilt from attempts (spec 001, AGENTS R15).
- The sync runs only when the bank fingerprint changes (spec 002 FR-016).
- The item bank's content (statements, keys, distractors) is authored outside this spec; this spec
  sets its rules.
- **To confirm in the plan of delivery T** (B19): ratings already stored on the old fine topics.
  Recommended: each student's ratings on the fine topics of one coarse topic are combined into the
  coarse topic as their mean, marked `approximate` with their provenance — as spec 001's legacy
  reconciliation does — and never rebuilt from attempts (AGENTS R15). The owner confirms this before
  T is implemented.

### User Story 25 - A cover for each course and unit of the route (Priority: P2) — PU

**Why this priority**: the KatIA pictures of the 10.° and 11.° worlds were drawn and approved on
2026-12-11 and never reached a student; the owner asked for them on 2026-12-19.

**Independent Test**: open the 11.° route's map, then the scenes of its first two units.

**Acceptance Scenarios**:

1. **US25-AS1** — **Given** a route course with a cover, **When** the student opens its map,
   **Then** the cover heads the route, and each unit's scene opens with that unit's picture when it
   has one.

### User Story 26 - A story that ties the unit's stops (Priority: P2) — HN

**Why this priority**: 8.°'s Álgebra ties its rooms with a story, a guide and KatIA's voice; the
owner asked for the same in 10.° and 11.° and approved the pilot on 2026-12-19.

**Independent Test**: open the 10.° route's map and the scene of its unit 1, answer its warm-up
questions, complete the unit.

**Acceptance Scenarios**:

1. **US26-AS1** — **Given** a unit with a story, **When** the student opens its scene, **Then** the
   story heads its cards and each «Antes de entrar» question answers on the spot, with the hint
   when wrong; **and When** every step of the unit is done, **Then** the scene closes with the
   unit's ending and where the story goes next.

### User Story 27 - A short step does not hold a student back (Priority: P1) — VE

**Why this priority**: the owner uses Oulad in her 10.° and 11.° classes of Trigonometry and
Calculus from 2027-01-18, 30 to 40 students a group. A walk of both courses on 2026-12-23 found 24
steps with 7 questions or fewer: a student who missed the first answers needed 17 answers to
complete one, seeing the same question six times in a row, while the rest of the unit stayed
locked.

**Independent Test**: a route course with a step of few items; miss its first five answers, then
answer right; then practise it again once every item was answered right in the session.

**Acceptance Scenarios**:

1. **US27-AS1** — **Given** a step whose first five answers were wrong, **When** the student
   answers 4 of the next 5 right, **Then** the step is completed and the next step of its unit
   opens, though the share of all its answers is under 70 %.
2. **US27-AS2** — **Given** a step whose items the student has all answered right in the
   session, **When** the student keeps practising it, **Then** practice serves none of the items
   of the last three answers, and never the same item twice in a row.

### User Story 28 - Every step has enough questions to practise (Priority: P1) — VP

**Why this priority**: VE's rule keeps a short step from holding a student back, but a step of 6
questions still shows them again and again. The owner reviewed and approved, on 2026-12-23, 96 new
questions for the 24 steps with 7 or fewer, before her classes start on 2027-01-18.

**Independent Test**: count the live questions of each subtopic step of both courses in the
committed banks.

**Acceptance Scenarios**:

1. **US28-AS1** — **Given** the committed banks of Trigonometría and Precálculo y cálculo, **When**
   each subtopic step of their routes is counted, **Then** every step holds at least 8 live
   questions.

### User Story 29 - The teacher sees the steps of the route (Priority: P1) — PD

**Why this priority**: the owner uses the route in class from 2027-01-18. After each class she
needs to know who is behind and on which step the group is held; the console showed ratings and
accuracy only, never a step, for Trigonometría and Precálculo y cálculo.

**Independent Test**: a route course, a teacher's group with two students, one of whom read the
first lesson and completed the next step; read the student's route and the group's.

**Acceptance Scenarios**:

1. **US29-AS1** — **Given** a student of the teacher's group in a route course, **When** the
   teacher opens the student's panel, **Then** it lists the student's steps by unit, each with the
   state the student's map shows and its right answers of all, and how many steps are done.
2. **US29-AS2** — **Given** a group of the teacher whose course has a route, **When** the teacher
   opens the group, **Then** it shows, per step, how many students are on it and how many did it,
   and per student the steps done and the step they are on.
3. **US29-AS3** — **Given** a step's sheet on the student's map, **When** the student reads how
   the step is completed, **Then** it names 4 right in 5 answers in a row and 5 answers with 70 %
   right, the numbers the server uses.
### User Story 30 - What other schools' Cálculo of 11.° teaches (Priority: P2) — CX

**Why this priority**: the coverage review of 2026-12-23 found the map covers the school's own
malla and the MEN DBA of 11.°, but one-sided and trigonometric limits, implicit and higher-order
derivatives and spherical coordinates had few or no questions; the owner asked for them before her
classes start on 2027-01-18.

**Independent Test**: find each of the 26 approved questions in the committed bank and the four
cards' new paragraphs.

**Acceptance Scenarios**:

1. **US30-AS1** — **Given** the committed bank and cards, **When** the 26 approved questions and
   the four cards are read, **Then** every question is live with its subtopic and a demand tag, and
   each card explains its new topic.

### User Story 31 - What each group brings on the first day (Priority: P2) — DE

**Why this priority**: the owner starts teaching Trigonometría (10.°) and Cálculo (11.°) with Oulad
on 2027-01-18 and wants to see on the first day what each group of 30 to 40 students brings from
the grade before. The course's own diagnostic (spec 001) draws 10 questions from the whole course to
set a starting rating; it does not ask about the grade before.

**Independent Test**: find the 24 approved questions in the committed banks, reserved and in their
entry topics, and none in the olympiad or Semillero banks.

**Acceptance Scenarios**:

1. **US31-AS1** — **Given** the committed banks, **When** the teacher builds a template from the
   catalogue's entry topics of her course, **Then** the 12 approved questions are there, reserved,
   three per area, and no practice, map or olympiad serves them.

## New Decisions and Contradictions

Decided by the owner on 2026-10-20 (second round); see § Clarifications.

| # | Point | Decision |
|---|---|---|
| N1 | Where the id manifest lives | `items/id_manifest.json`, outside `items/bank/` so the sync never reads it as a course (FR-011). |
| N2 | What «audited» means for the recalibration script | An additive table of difficulty changes on both engines, not a log file, so the record survives deploys (FR-032). |
| N3 | Un-retiring an item | Allowed by removing the mark; the manifest keeps it pinned to its course and topic (FR-033). |
| B19 | Topics too fine | The coarse topic carries the rating; the fine label becomes `subtopic`, for study reports (FR-040 … FR-043). Migration of stored fine-topic ratings: to confirm in the plan. |
| EU1 | Locks on the 10.° and 11.° route | Owner, 2026-12-18, chose «se bloquean como en 8.°» over steps that only light up. The planner's rules, sent to her the same day: the lock is within each unit, the first step of every unit is open (the units are the school's terms), and a step done before stays done (FR-117). |
| VE1 | Steps with few questions | Owner, 2026-12-23, chose «Las dos» among a new completion rule, more questions or both: first the rule (FR-128) and the rotation (FR-129), so no student is held by a step during the first weeks of class; then about 100 new questions for the steps with 7 or fewer, for her review, in a later delivery. The cumulative 70 % rule stays, so no step done before is undone. |
| VP1 | The short steps' new questions | Owner, 2026-12-23: reviewed the 96 questions in a sheet with one decision per question and answered «aprobadas las preguntas»; all 96 enter as written. One statement, «¿Cuál de estos números es irracional?», repeated a Semillero question word for word (FR-101), so it reads «De estos cuatro números, solo uno es irracional. ¿Cuál es?» with the same options and key. |
| PD1 | The teacher's view of the route | Owner, 2026-12-23: «Sí, prepáralo», to the planner's question whether to prepare for Luis a view of the steps each student is on, with the rule's new text. The view reuses the student's own computation of the route and the sections go in the panels she already opens; no new screen, no schema change. |
| CX1 | Calculus extras of 11.° | Owner, 2026-12-23: chose «Escríbelas» over adding integrals or waiting, reviewed the 26 questions and four card changes in a sheet and answered «Todo aprobado»; all enter as written. They go into existing subtopics (implicit differentiation into «regla de la cadena», higher-order derivatives into «reglas de derivación», the acceleration question into «movimiento y razón de cambio», spherical coordinates into «coordenadas polares»), so the map's closed lists do not change. |
| DE1 | The entry diagnostic | Owner, 2026-12-24: «Las 3» to the planner's offer of a first-day diagnostic, then «Apruebo todas» after reviewing 24 questions in a sheet with one decision per question. She added «cuidado con cortar los =» and asked that chains of = be aligned on the = (FR-142). The planner's proposal, which she reviewed in the same sheet: the questions are reserved items in each course under «Entrada» topics, given through «Exámenes» as a practice test, one copy per group (a template's results gather every student of its author who took it); the only code change lets reserved items carry those topics. |

## Out of Scope *(mandatory)*

- The rating arithmetic and the item-difficulty update after an answer — spec 001.
- The schema-version mechanics and the bank fingerprint itself — spec 002.
- Exams and the teacher's templates — spec 006, beyond not serving a retired item.
- `items/source/` and the textbook extraction, except the EPA8 generator check (survey § 8) and
  the drafts generator (BR), which only reads it.
- Choosing which drafts enter a test, rewriting their data so they are unseen, and drafting the
  extraction's open answers (BR): the committee's.
- V1 beyond keeping it working until it is retired (roadmap F-10).
- Writing the olympiad's unseen questions and choosing which items enter a test (the olympiad's
  question committee, adjustment 8); O gives them a place, IM lets the admin load them, and both
  only serve them.
- Approving a card's or lesson's text (FC, LE): they are shown as their authors commit them; the
  owner reviews them in the pull request. Eleven-block lessons for 10.° and 11.° (LE uses the
  cards' path instead; RM's route walks the map's subtopics, not lessons). Locking a step of the
  route by its prerequisites (RM): the walk is free until the owner decides otherwise.
- Editing an imported question in place (IM): a correction is retired and imported again, so the
  question students saw keeps its text in their history.
- Sharing a teacher's questions with colleagues, moving one into Oulad's bank, and checking its key
  with AI (MB); an option with both text and an image, and images in the options of Oulad's bank
  files (MC).

## Traceability *(mandatory)*

Rows of delivery A cite tests that exist today; the rest are filled by the pull request that
closes their delivery.

| Requirement / Scenario | Delivery | Test |
|---|---|---|
| FR-155 | UY | `frontend/e2e/entry-lessons-design.spec.ts › la entrada y el registro llevan un solo acento, el violeta de la marca (FR-155)` |
| FR-156 | UY | `frontend/e2e/entry-lessons-design.spec.ts › la entrada, el registro y la lección usan una sola escala de letra (FR-156)` |
| FR-157 | UY | `frontend/e2e/entry-lessons-design.spec.ts › la entrada y el registro llevan íconos de línea, no emojis, y botones de 44 px (FR-157)` |
| FR-158 | UY | `frontend/e2e/entry-lessons-design.spec.ts › la lección lleva el violeta de la marca y títulos de la escala (FR-158)` |
| FR-150 | UX | `frontend/e2e/student-app-design.spec.ts › un solo acento: el violeta de la marca, sin turquesa (FR-150)` |
| FR-151 | UX | `frontend/e2e/student-app-design.spec.ts › una sola escala de tamaños de letra (FR-151)` |
| FR-152 | UX | `frontend/e2e/student-app-design.spec.ts › la navegación lleva íconos de línea, no emojis (FR-152)` |
| FR-153 | UX | `frontend/e2e/student-app-design.spec.ts › los botones del menú y de las tarjetas miden al menos 44 px (FR-153)` |
| FR-154 | UX | `frontend/e2e/student-app-design.spec.ts › el texto de botones y enlaces no lleva flechas ni etiquetas en mayúsculas (FR-154)` |
| FR-159 | VA | `frontend/e2e/practice-correct-answer.spec.ts › la barra del paso es una fila: volver, el paso y cinco puntos con «N de 4 aciertos» (FR-159)`<br>`frontend/e2e/class-screens.spec.ts › la práctica de un paso dice qué paso es y vuelve a la ruta sin salir de la materia (FR-135)` |
| FR-160 | VA | `frontend/e2e/practice-correct-answer.spec.ts › en Materias, una materia con ruta tiene «Continuar mi ruta» y «Practicar libre» (FR-160)`<br>`frontend/e2e/class-screens.spec.ts › con el diagnóstico hecho, entrar a una materia con ruta abre la ruta (FR-138)` |
| FR-161 | VA | `frontend/e2e/practice-correct-answer.spec.ts › la pregunta lleva solo el enunciado y, tras fallar, «Siguiente pregunta» va antes de «¿Por qué? Pregúntale a KatIA» (FR-161)` |
| FR-162 | VB | `frontend/e2e/entry-route-sketch.spec.ts › la barra del curso queda arriba con su avance y «Continuar mi ruta» es el botón principal (FR-162)`<br>`frontend/e2e/route-map-design.spec.ts › «Continuar mi ruta» queda abajo y lleva al paso actual (FR-146)` |
| FR-163 | VB | `frontend/e2e/student-functions.spec.ts › abre con el paso actual arriba y un paso bloqueado dice qué lo abre (FR-165)`<br>`frontend/e2e/route-map.spec.ts › el cartel abre la escena de la unidad y un paso bloqueado no se abre (spec 008 FR-117, FR-119)` |
| FR-178 | VF | `tests/unit/domain/test_spec008_vf_preguntas_iniciales.py::test_spec008_vf_every_trigonometry_and_calculus_lesson_has_three_opening_questions`<br>`tests/unit/domain/test_spec008_vf_preguntas_iniciales.py::test_spec008_vf_a_bad_opening_question_is_refused`<br>`tests/integration/test_spec008_fc_fichas_api.py::test_spec008_vf_a_lesson_carries_its_three_opening_questions`<br>`frontend/e2e/lesson-warmup.spec.ts › empieza con tres preguntas, una a la vez, con las opciones en otro orden (FR-178)`<br>`frontend/e2e/lesson-warmup.spec.ts › «Ir directo a la lección» salta las preguntas sin marcar el paso (FR-178)` |
| FR-179 | VF | `frontend/e2e/lesson-warmup.spec.ts › con las tres bien puede saltarse la lectura y el paso queda hecho (FR-179)`<br>`frontend/e2e/lesson-warmup.spec.ts › si falla alguna, la lección sigue por partes hasta «Terminé la lección» (FR-179, FR-180)` |
| FR-180 | VF | `frontend/e2e/lesson-warmup.spec.ts › si falla alguna, la lección sigue por partes hasta «Terminé la lección» (FR-179, FR-180)` |
| FR-165 | VD | `frontend/e2e/route-next-step.spec.ts › abre con «Tu siguiente paso» y un solo botón, que abre el paso (FR-165, FR-167)`<br>`frontend/e2e/route-next-step.spec.ts › en pantalla ancha, «Tu siguiente paso» va a la derecha del mapa (FR-165)`<br>`frontend/e2e/student-functions.spec.ts › abre con el paso actual arriba y un paso bloqueado dice qué lo abre (FR-165)` |
| FR-166 | VD | `frontend/e2e/route-next-step.spec.ts › dice qué trae cada paso que sigue y qué lo abre, sin tocarlo (FR-166)`<br>`frontend/e2e/route-map.spec.ts › el cartel abre la escena de la unidad y un paso bloqueado no se abre (spec 008 FR-117, FR-119)` |
| FR-167 | VD | `frontend/e2e/route-next-step.spec.ts › abre con «Tu siguiente paso» y un solo botón, que abre el paso (FR-165, FR-167)`<br>`frontend/e2e/route-map-design.spec.ts › «Continuar mi ruta» queda abajo y lleva al paso actual (FR-146)` |
| FR-168 | VD | `frontend/e2e/route-next-step.spec.ts › las fichas de la unidad se abren en una hoja y una lección con candado lo dice (FR-168)` |
| FR-169 | VD | `frontend/e2e/route-next-step.spec.ts › una lección con candado lo dice y vuelve a la ruta, no culpa a la conexión (FR-169)` |
| FR-164 | VC | `frontend/e2e/route-continue.spec.ts › en el primer paso, tocarlo abre el paso para practicar (FR-164)`<br>`frontend/e2e/route-continue.spec.ts › si el paso actual es una lección, la abre (FR-164)` |
| FR-145 | UR | `frontend/e2e/route-map-design.spec.ts › el tramo recorrido va en violeta sólido y lo que falta, punteado (FR-145)` |
| FR-146 | UR | `frontend/e2e/route-map-design.spec.ts › «Continuar mi ruta» queda abajo y lleva al paso actual (FR-146)`<br>`frontend/e2e/route-map-design.spec.ts › sin paso actual no aparece «Continuar mi ruta» (FR-146)` |
| FR-147 | UR | `frontend/e2e/route-map-design.spec.ts › el índice de unidades marca la del paso actual y lleva a cada cartel (FR-147)` |
| FR-148 | UR | `frontend/e2e/route-map-design.spec.ts › en pantalla ancha la hoja del paso se abre al lado del mapa; en el celular, abajo (FR-148)` |
| FR-149 | UR | `frontend/e2e/route-map-design.spec.ts › el botón para hablar con KatIA lleva la gata simplificada (FR-149)` |
| FR-143 | UE | `frontend/e2e/student-functions.spec.ts › abre con el paso actual arriba y un paso bloqueado dice qué lo abre (FR-165)`<br>`frontend/e2e/student-functions.spec.ts › «Volver» deja el mapa y va a las materias, sin volver al mismo mapa (FR-143)` |
| FR-144 | UE | `frontend/e2e/student-functions.spec.ts › si no se pudo marcar leída, lo dice y no se va (FR-144)`<br>`frontend/e2e/route-map.spec.ts › «Terminé la lección» marca la lección leída y vuelve al mapa (spec 008 FR-097)` |
| FR-135 | UC | `frontend/e2e/class-screens.spec.ts › la práctica de un paso dice qué paso es y vuelve a la ruta sin salir de la materia (FR-135)`<br>`frontend/e2e/class-screens.spec.ts › al completar el paso avisa y ofrece el siguiente (FR-135)` |
| FR-136 | UC | `frontend/e2e/class-screens.spec.ts › una recarga sigue en la misma práctica y conserva «Mapa» (FR-136)` |
| FR-137 | UC | `frontend/e2e/class-screens.spec.ts › en el celular, con una materia abierta, «Mapa» va en la barra de abajo (FR-137)` |
| FR-138 | UC | `frontend/e2e/class-screens.spec.ts › con el diagnóstico hecho, entrar a una materia con ruta abre la ruta (FR-138)`<br>`frontend/e2e/practice.spec.ts › seleccionar un curso carga la primera pregunta` |
| US1-AS1 | A | `tests/unit/scripts/test_validate_bank.py::test_an_unescaped_backslash_in_latex_is_an_error`<br>`tests/unit/scripts/test_validate_bank.py::test_an_empty_or_non_text_topic_is_an_error`<br>`tests/unit/scripts/test_validate_bank.py::test_an_id_that_is_not_text_is_an_error`<br>`tests/unit/scripts/test_validate_bank.py::test_tags_must_be_a_list_of_text`<br>`tests/unit/scripts/test_validate_bank.py::test_an_image_that_does_not_exist_is_an_error`<br>`tests/unit/scripts/test_validate_bank.py::test_a_course_missing_from_the_course_map_is_an_error`<br>`tests/unit/scripts/test_validate_bank.py::test_a_well_formed_item_passes` |
| US1-AS2 | A | `tests/integration/test_sqlite_bank_sync_failure.py::test_a_failed_bank_sync_releases_the_database` |
| US1-AS3 | A | `tests/integration/test_bank_duplicate_id.py::test_a_new_duplicate_id_keeps_the_last_files_item`<br>`tests/integration/test_bank_duplicate_id.py::test_an_existing_duplicate_id_keeps_the_last_files_item` |
| US5-AS1 | T | `tests/unit/infrastructure/test_bank_content.py::test_dian_and_epa8_are_regrouped`<br>`tests/integration/test_spec008_t_topics.py::test_spec008_the_sync_stores_the_subtopic` |
| US5-AS2 | T | `tests/integration/test_spec008_t_topics.py::test_spec008_two_answers_in_one_coarse_topic_move_one_rating` |
| US5-AS3 | T | `tests/integration/test_spec008_t_topics.py::test_spec008_the_subtopic_report_counts_across_courses`<br>`tests/integration/test_spec008_t_topics.py::test_spec008_stats_and_teacher_view_carry_the_report`<br>`frontend/e2e/stats.spec.ts › muestra el reporte por subtema, del más débil al más firme (spec 008 US5-AS3)` |
| US5-AS4 | T | `tests/unit/scripts/test_validate_bank.py::test_a_small_topic_warns_and_passes` |
| US6-AS1 | R | `tests/integration/test_spec008_r_reserved.py::test_spec008_r_practice_never_serves_a_reserved_item`<br>`tests/integration/test_spec008_r_reserved.py::test_spec008_r_exams_and_the_diagnostic_skip_a_reserved_item` |
| US6-AS2 | R | `tests/integration/test_spec008_r_reserved.py::test_spec008_r_a_template_serves_a_reserved_item` |
| US6-AS3 | R | `tests/integration/test_spec008_r_reserved.py::test_spec008_r_a_reserved_item_is_stamped_and_released` |
| US7-AS1 | O | `tests/integration/test_spec008_o_olympiad.py::test_spec008_o_a_semillero_student_of_the_grade_finds_and_practises_it`<br>`tests/unit/scripts/test_build_olympiad_bank.py::test_spec008_o_each_bank_is_its_grades_sources_copied` |
| US7-AS2 | O | `tests/integration/test_spec008_o_olympiad.py::test_spec008_o_an_olympiad_answer_moves_the_olympiad_rating_only` |
| US7-AS3 | O | `tests/unit/scripts/test_build_olympiad_bank.py::test_spec008_o_the_committed_olympiad_banks_pass_the_check`<br>`tests/unit/scripts/test_build_olympiad_bank.py::test_spec008_o_a_hand_edited_olympiad_bank_fails_the_check` |
| US8-AS1 | IM | `tests/integration/test_spec008_im_import.py::test_spec008_im_review_then_import_reserved` |
| US8-AS2 | IM | `tests/integration/test_spec008_im_import.py::test_spec008_im_errors_stop_the_import`<br>`frontend/e2e/spec008-im-items.spec.ts › el administrador revisa el archivo, corrige el error, importa y retira una pregunta` |
| US8-AS3 | IM | `tests/integration/test_spec008_im_import.py::test_spec008_im_list_and_retire` |
| US33-AS1 | MB | `tests/integration/test_spec008_mb_own_items.py::test_spec008_mb_the_bank_is_its_teachers_alone`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › se escribe con los botones de fórmula y se ve como el estudiante (spec 008 FR-175)` |
| US33-AS2 | MB | `tests/integration/test_spec008_mb_own_items.py::test_spec008_mb_a_draft_waits_out_of_the_exams`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › la fórmula sin cerrar avisa y se cierra; incompleta queda en borrador (spec 008 FR-171, FR-175)` |
| US33-AS3 | MB | `tests/integration/test_spec008_mb_own_items.py::test_spec008_mb_the_image_travels_with_the_question`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › la imagen se recorta en el navegador, con su tamaño y su descripción (spec 008 FR-173)` |
| US33-AS4 | MB | `tests/integration/test_spec008_mb_own_items.py::test_spec008_mb_an_exam_of_the_bank_and_their_own`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › el examen toma preguntas de Oulad y propias (spec 008 FR-172)` |
| US33-AS5 | MC | `tests/integration/test_spec008_mb_own_items.py::test_spec008_mc_an_exam_with_images_in_the_options`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › una opción puede ser una imagen, y se ve como en el examen (spec 008 FR-176)` |
| US33-AS6 | MD | `tests/integration/test_spec008_mb_own_items.py::test_spec008_md_a_met_question_is_deleted`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › una pregunta ya presentada se borra desde la lista (spec 008 FR-177)` |
| US2-AS1 | V | `tests/unit/scripts/test_validate_bank.py::test_spec008_v_a_difficulty_outside_400_2000_or_not_an_integer_fails`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_v_an_integer_difficulty_in_400_2000_passes` |
| US2-AS2 | V | `tests/unit/scripts/test_validate_bank.py::test_spec008_v_an_id_whose_course_changed_fails_naming_both_values`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_v_an_id_whose_topic_changed_fails_naming_both_values`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_v_a_new_id_fails_until_the_script_adds_it`<br>`tests/unit/scripts/test_id_manifest.py::test_spec008_v_the_script_only_appends` |
| US2-AS3 | V | `tests/unit/scripts/test_build_epa8_bank.py::test_spec008_v_a_hand_edited_epa8_bank_fails_the_check`<br>`tests/unit/scripts/test_build_epa8_bank.py::test_spec008_v_the_committed_epa8_bank_passes_the_check` |
| US3-AS1 | C | `tests/unit/domain/test_spec008_c_catalogue.py::test_spec008_c_every_bank_course_has_a_block_and_a_name`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_c_the_validator_reads_the_catalogue`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_c_a_course_with_no_explicit_name_fails`<br>`tests/integration/test_spec008_c_courses.py::test_spec008_c_both_engines_sync_the_catalogues_block_and_name` |
| US3-AS2 | C | `tests/unit/domain/test_spec008_c_catalogue.py::test_spec008_c_a_semillero_file_gives_block_grade_and_name`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_c_a_semillero_file_name_must_give_a_grade`<br>`tests/integration/test_spec008_c_courses.py::test_spec008_c_a_semillero_file_syncs_as_its_grade_without_an_entry` |
| US4-AS1 | L | `tests/integration/test_spec008_l_item_life.py::test_spec008_l_history_keeps_a_retired_item`<br>`tests/integration/test_spec008_l_item_life.py::test_spec008_l_a_retired_item_is_stamped_and_kept`<br>`tests/integration/test_spec008_l_item_life.py::test_spec008_l_practice_never_serves_a_retired_item`<br>`tests/integration/test_spec008_l_serving.py::test_spec008_l_new_exams_and_the_diagnostic_skip_a_retired_item`<br>`tests/integration/test_spec008_l_serving.py::test_spec008_l_a_template_with_a_retired_item_is_refused`<br>`tests/integration/test_spec008_l_serving.py::test_spec008_l_pvp_never_draws_a_retired_item` |
| US4-AS2 | L | `tests/integration/test_spec008_l_item_life.py::test_spec008_l_an_untouched_bank_difficulty_keeps_the_calibration`<br>`tests/integration/test_spec008_l_item_life.py::test_spec008_l_an_edited_bank_difficulty_wins` |
| US4-AS3 | L | `tests/integration/test_spec008_l_recalibration.py::test_spec008_l_a_dry_run_counts_and_writes_nothing`<br>`tests/integration/test_spec008_l_recalibration.py::test_spec008_l_apply_records_every_change` |
| FR-001 | A | `tests/unit/scripts/test_validate_bank.py::test_two_amounts_in_one_sentence_are_flagged`<br>`tests/unit/scripts/test_validate_bank.py::test_the_bank_has_no_prose_read_as_math`<br>`tests/unit/scripts/test_validate_bank.py::test_an_unescaped_backslash_in_latex_is_an_error`<br>`tests/unit/scripts/test_validate_bank.py::test_a_newline_that_cuts_a_formula_is_an_error`<br>`tests/unit/scripts/test_validate_bank.py::test_an_empty_or_non_text_topic_is_an_error`<br>`tests/unit/scripts/test_validate_bank.py::test_an_id_that_is_not_text_is_an_error`<br>`tests/unit/scripts/test_validate_bank.py::test_tags_must_be_a_list_of_text`<br>`tests/unit/scripts/test_validate_bank.py::test_an_image_that_does_not_exist_is_an_error`<br>`tests/unit/scripts/test_validate_bank.py::test_a_course_missing_from_the_course_map_is_an_error`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_c_the_validator_reads_the_catalogue` |
| FR-002 | A | `tests/unit/infrastructure/test_bank_content.py::test_no_item_offers_the_same_answer_twice`<br>`tests/unit/infrastructure/test_bank_content.py::test_copies_of_a_question_share_the_key` |
| FR-003 | A | `tests/integration/test_sqlite_bank_sync_failure.py::test_a_failed_bank_sync_releases_the_database` |
| FR-004 | A | `tests/integration/test_bank_duplicate_id.py::test_a_new_duplicate_id_keeps_the_last_files_item`<br>`tests/integration/test_bank_duplicate_id.py::test_an_existing_duplicate_id_keeps_the_last_files_item` |
| FR-005 | A | `tests/integration/test_spec002_d1_startup.py::test_spec002_d1_a_changed_course_map_resyncs_the_bank` |
| FR-006 | A | `tests/api/test_calibrator_once.py::test_the_calibrator_is_loaded_once_per_process`<br>`tests/api/test_calibrator_once.py::test_without_a_model_the_shared_calibrator_returns_the_raw_value` |
| FR-007 | A | `tests/unit/application/test_repository_contracts.py::test_retired_methods_stay_gone` |
| FR-040 | T | `tests/unit/scripts/test_validate_bank.py::test_subtopic_must_be_text`<br>`tests/integration/test_spec008_t_topics.py::test_spec008_the_sync_stores_the_subtopic`<br>`tests/integration/test_spec008_t_topics.py::test_spec008_two_answers_in_one_coarse_topic_move_one_rating` |
| FR-041 | T | `tests/unit/infrastructure/test_bank_content.py::test_dian_and_epa8_are_regrouped`<br>`tests/integration/test_spec008_t_merge.py::test_spec008_the_repair_script_reads_the_committed_regrouping` |
| FR-042 | T | `tests/integration/test_spec008_t_topics.py::test_spec008_the_subtopic_report_counts_across_courses`<br>`tests/integration/test_spec008_t_topics.py::test_spec008_stats_and_teacher_view_carry_the_report` |
| FR-043 | T | `tests/unit/scripts/test_validate_bank.py::test_a_small_topic_warns_and_passes` |
| FR-010 | V | `tests/unit/scripts/test_validate_bank.py::test_spec008_v_a_difficulty_outside_400_2000_or_not_an_integer_fails`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_v_an_integer_difficulty_in_400_2000_passes`<br>`tests/unit/domain/test_spec008_v_bank_rules.py::test_spec008_v_difficulty_rule`<br>`tests/unit/infrastructure/test_bank_validator.py::TestValidateItem::test_spec008_v_out_of_range_difficulty_is_an_error`<br>`tests/unit/scripts/test_build_epa8_bank.py::test_spec008_v_the_generator_applies_the_bank_difficulty_rule`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_v_agents_states_the_validators_difficulty_range`<br>`tests/unit/infrastructure/test_bank_content.py::test_spec008_v_every_bank_difficulty_is_an_integer_in_400_2000` |
| FR-011 | V | `tests/unit/scripts/test_validate_bank.py::test_spec008_v_an_id_whose_course_changed_fails_naming_both_values`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_v_an_id_whose_topic_changed_fails_naming_both_values`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_v_a_new_id_fails_until_the_script_adds_it`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_v_a_manifest_id_missing_from_the_bank_fails`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_v_a_missing_manifest_fails`<br>`tests/unit/domain/test_spec008_v_bank_rules.py::test_spec008_v_manifest_rules`<br>`tests/unit/scripts/test_id_manifest.py::test_spec008_v_the_script_only_appends`<br>`tests/unit/scripts/test_id_manifest.py::test_spec008_v_a_changed_or_removed_entry_against_the_base_fails`<br>`tests/unit/scripts/test_id_manifest.py::test_spec008_v_the_bank_job_checks_the_manifest_against_the_base`<br>`tests/unit/infrastructure/test_bank_content.py::test_spec008_v_the_committed_manifest_matches_the_bank` |
| FR-012 | V | `tests/unit/scripts/test_build_epa8_bank.py::test_spec008_v_a_hand_edited_epa8_bank_fails_the_check`<br>`tests/unit/scripts/test_build_epa8_bank.py::test_spec008_v_the_committed_epa8_bank_passes_the_check`<br>`tests/unit/scripts/test_build_epa8_bank.py::test_spec008_v_the_bank_job_runs_the_epa8_check` |
| FR-020 | C | `tests/integration/test_spec008_c_courses.py::test_spec008_c_synced_courses_keep_their_block_and_name`<br>`tests/unit/domain/test_spec008_c_catalogue.py::test_spec008_c_every_bank_course_has_a_block_and_a_name`<br>`tests/unit/domain/test_spec008_c_catalogue.py::test_spec008_c_the_catalogue_imports_only_the_standard_library`<br>`tests/unit/infrastructure/test_spec008_c_one_catalogue.py::test_spec008_c_neither_repository_holds_a_course_map`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_c_the_validator_reads_the_catalogue`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_c_a_catalogue_course_with_no_file_fails`<br>`tests/integration/test_spec008_c_courses.py::test_spec008_c_both_engines_sync_the_catalogues_block_and_name`<br>`tests/integration/test_spec008_c_courses.py::test_spec008_c_an_unknown_course_is_not_synced`<br>`tests/unit/infrastructure/test_spec008_c_one_catalogue.py::test_spec008_c_the_fingerprint_hashes_the_catalogue`<br>`tests/unit/scripts/test_spec002_d3_db_sync_check.py::test_spec008_c_a_course_map_in_a_repository_fails` |
| FR-021 | C | `tests/unit/domain/test_spec008_c_catalogue.py::test_spec008_c_a_semillero_file_gives_block_grade_and_name`<br>`tests/unit/domain/test_spec008_c_catalogue.py::test_spec008_c_a_semillero_name_outside_the_rule_is_refused`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_c_a_course_with_no_explicit_name_fails`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_c_a_semillero_file_name_must_give_a_grade`<br>`tests/integration/test_spec008_c_courses.py::test_spec008_c_a_semillero_file_syncs_as_its_grade_without_an_entry` |
| FR-030 | L | `tests/integration/test_spec008_l_item_life.py::test_spec008_l_no_item_row_is_ever_deleted`<br>`tests/integration/test_spec008_l_item_life.py::test_spec008_l_a_retired_item_is_stamped_and_kept`<br>`tests/integration/test_spec008_l_item_life.py::test_spec008_l_practice_never_serves_a_retired_item`<br>`tests/integration/test_spec008_l_item_life.py::test_spec008_l_block_counts_skip_retired_items`<br>`tests/integration/test_spec008_l_serving.py::test_spec008_l_new_exams_and_the_diagnostic_skip_a_retired_item`<br>`tests/integration/test_spec008_l_serving.py::test_spec008_l_a_template_with_a_retired_item_is_refused`<br>`tests/integration/test_spec008_l_serving.py::test_spec008_l_pvp_never_draws_a_retired_item`<br>`tests/integration/test_spec008_l_serving.py::test_spec008_l_a_started_exam_grades_an_item_retired_since`<br>`tests/integration/test_spec008_l_serving.py::test_spec008_l_an_answer_to_an_item_retired_after_serving_is_accepted`<br>`tests/unit/test_architecture_layers.py::test_spec008_l_only_serving_reads_filter_retired_items`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_l_retired_must_be_a_boolean`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_l_retired_items_do_not_count_for_a_small_topic`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_l_a_manifest_id_missing_from_the_bank_names_the_retired_mark`<br>`tests/unit/scripts/test_build_epa8_bank.py::test_spec008_l_the_generator_carries_the_retired_mark` |
| FR-031 | L | `tests/integration/test_spec008_l_item_life.py::test_spec008_l_an_untouched_bank_difficulty_keeps_the_calibration`<br>`tests/integration/test_spec008_l_item_life.py::test_spec008_l_an_edited_bank_difficulty_wins`<br>`tests/integration/test_spec008_l_item_life.py::test_spec008_l_an_edit_equal_to_the_stored_difficulty_changes_nothing`<br>`tests/integration/test_spec008_l_item_life.py::test_spec008_l_the_first_sync_after_the_migration_keeps_every_difficulty`<br>`tests/integration/test_spec008_l_item_life.py::test_spec008_l_the_upgrade_forces_one_sync` |
| FR-032 | L | `tests/unit/domain/test_spec008_l_recalibration.py::test_spec008_l_dstar_inverts_the_expected_score`<br>`tests/unit/domain/test_spec008_l_recalibration.py::test_spec008_l_the_plan_skips_retired_few_attempts_and_small_changes`<br>`tests/integration/test_spec008_l_recalibration.py::test_spec008_l_a_dry_run_counts_and_writes_nothing`<br>`tests/integration/test_spec008_l_recalibration.py::test_spec008_l_apply_records_every_change`<br>`tests/integration/test_spec008_l_recalibration.py::test_spec008_l_an_item_moved_since_the_plan_is_skipped`<br>`tests/integration/test_spec008_l_recalibration.py::test_spec008_l_the_script_migrates_nothing` |
| FR-034 | L | `tests/integration/test_spec008_l_item_life.py::test_spec008_l_the_orphan_repair_counts_then_retires` |
| FR-035 | R | `tests/integration/test_spec008_r_reserved.py::test_spec008_r_a_reserved_item_is_stamped_and_released`<br>`tests/integration/test_spec008_r_reserved.py::test_spec008_r_practice_never_serves_a_reserved_item`<br>`tests/integration/test_spec008_r_reserved.py::test_spec008_r_exams_and_the_diagnostic_skip_a_reserved_item`<br>`tests/integration/test_spec008_r_reserved.py::test_spec008_r_a_template_serves_a_reserved_item` |
| FR-036 | R | `tests/unit/scripts/test_validate_bank.py::test_spec008_r_reserved_must_be_a_boolean`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_r_reserved_items_do_not_count_for_a_small_topic` |
| FR-037 | O | `tests/unit/domain/test_spec008_o_olympiad.py::test_spec008_o_one_course_per_grade_in_the_semillero_block`<br>`tests/unit/domain/test_spec008_o_olympiad.py::test_spec008_o_only_a_semillero_student_of_the_grade_has_it`<br>`tests/integration/test_spec008_o_olympiad.py::test_spec008_o_the_sync_creates_one_course_per_grade`<br>`tests/integration/test_spec008_o_olympiad.py::test_spec008_o_a_semillero_student_of_the_grade_finds_and_practises_it` |
| FR-038 | O | `tests/unit/domain/test_spec008_o_olympiad.py::test_spec008_o_each_grade_takes_its_semillero_and_its_colegio_group`<br>`tests/unit/domain/test_spec008_o_olympiad.py::test_spec008_o_a_copy_keeps_the_source_under_its_own_id`<br>`tests/unit/domain/test_spec008_o_olympiad.py::test_spec008_o_reserved_sources_stay_out_and_retired_ones_stay_retired`<br>`tests/unit/domain/test_spec008_o_olympiad.py::test_spec008_o_own_items_are_added_as_written`<br>`tests/unit/scripts/test_build_olympiad_bank.py::test_spec008_o_each_bank_is_its_grades_sources_copied`<br>`tests/integration/test_spec008_o_olympiad.py::test_spec008_o_an_olympiad_answer_moves_the_olympiad_rating_only` |
| FR-039 | O | `tests/unit/scripts/test_build_olympiad_bank.py::test_spec008_o_the_committed_olympiad_banks_pass_the_check`<br>`tests/unit/scripts/test_build_olympiad_bank.py::test_spec008_o_a_hand_edited_olympiad_bank_fails_the_check`<br>`tests/unit/domain/test_spec008_o_olympiad.py::test_spec008_o_a_published_id_never_leaves_the_bank` |
| FR-050 | IM | `tests/unit/domain/test_spec008_im_import.py::test_spec008_im_a_valid_question_goes_to_its_grades_olympiad_course_reserved`<br>`tests/unit/domain/test_spec008_im_import.py::test_spec008_im_the_files_shape`<br>`tests/integration/test_spec008_im_import.py::test_spec008_im_review_then_import_reserved` |
| FR-051 | IM | `tests/unit/domain/test_spec008_im_import.py::test_spec008_im_what_a_question_needs`<br>`tests/integration/test_spec008_im_import.py::test_spec008_im_errors_stop_the_import` |
| FR-052 | IM | `tests/unit/domain/test_spec008_im_import.py::test_spec008_im_a_repeated_or_known_question`<br>`tests/integration/test_spec008_im_import.py::test_spec008_im_review_then_import_reserved` |
| FR-053 | IM | `tests/integration/test_spec008_im_import.py::test_spec008_im_review_then_import_reserved`<br>`tests/integration/test_spec008_im_import.py::test_spec008_im_errors_stop_the_import` |
| FR-054 | IM | `tests/integration/test_spec008_im_import.py::test_spec008_im_review_then_import_reserved` |
| FR-055 | IM | `tests/integration/test_spec008_im_import.py::test_spec008_im_list_and_retire`<br>`frontend/e2e/spec008-im-items.spec.ts › el administrador revisa el archivo, corrige el error, importa y retira una pregunta` |
| FR-170 | MB | `tests/integration/test_spec008_mb_own_items.py::test_spec008_mb_the_bank_is_its_teachers_alone`<br>`tests/integration/test_spec008_mb_own_items.py::test_spec008_mb_only_the_courses_of_their_groups`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › el banco va por materia, con sus borradores y la búsqueda (spec 008 FR-170)` |
| FR-171 | MB | `tests/unit/domain/test_spec008_mb_own_items.py::test_spec008_mb_a_complete_question_lacks_nothing`<br>`tests/unit/domain/test_spec008_mb_own_items.py::test_spec008_mb_a_draft_names_what_it_lacks`<br>`tests/unit/domain/test_spec008_mb_own_items.py::test_spec008_mb_what_no_draft_may_hold`<br>`tests/unit/domain/test_spec008_mb_own_items.py::test_spec008_mb_nothing_written_is_no_draft`<br>`tests/integration/test_spec008_mb_own_items.py::test_spec008_mb_a_draft_waits_out_of_the_exams` |
| FR-172 | MB | `tests/integration/test_spec008_mb_own_items.py::test_spec008_mb_an_exam_of_the_bank_and_their_own`<br>`tests/integration/test_spec008_mb_own_items.py::test_spec008_mb_the_bank_is_its_teachers_alone`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › el examen toma preguntas de Oulad y propias (spec 008 FR-172)` |
| FR-173 | MB | `tests/integration/test_spec008_mb_own_items.py::test_spec008_mb_the_image_travels_with_the_question`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › la imagen se recorta en el navegador, con su tamaño y su descripción (spec 008 FR-173)`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › una imagen muy pequeña avisa que se verá borrosa (spec 008 FR-173)` |
| FR-174 | MB | `tests/integration/test_spec008_mb_own_items.py::test_spec008_mb_an_exam_of_the_bank_and_their_own`<br>`tests/integration/test_spec008_mb_own_items.py::test_spec008_mb_a_question_leaves_the_bank`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › descartar cambios se confirma, y borrar una pregunta la saca de la lista (spec 008 FR-174)` |
| FR-175 | MB | `tests/unit/domain/test_spec008_mb_own_items.py::test_spec008_mb_formulas_and_money`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › se escribe con los botones de fórmula y se ve como el estudiante (spec 008 FR-175)`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › la fórmula sin cerrar avisa y se cierra; incompleta queda en borrador (spec 008 FR-171, FR-175)`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › en el celular se escribe y se ve en dos pestañas, sin salirse del ancho (spec 008 FR-175)` |
| FR-176 | MC | `tests/unit/domain/test_spec008_mb_own_items.py::test_spec008_mc_an_option_image_is_a_text_and_back`<br>`tests/unit/domain/test_spec008_mb_own_items.py::test_spec008_mc_the_same_image_twice_is_a_repeated_option`<br>`tests/integration/test_spec008_mb_own_items.py::test_spec008_mc_the_options_are_images`<br>`tests/integration/test_spec008_mb_own_items.py::test_spec008_mc_an_exam_with_images_in_the_options`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › una opción puede ser una imagen, y se ve como en el examen (spec 008 FR-176)`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › la imagen pegada en una opción es de esa opción, y se quita sola (spec 008 FR-176)` |
| FR-177 | MD | `tests/integration/test_spec008_mb_own_items.py::test_spec008_md_a_met_question_is_deleted`<br>`frontend/e2e/spec008-mb-my-items.spec.ts › una pregunta ya presentada se borra desde la lista (spec 008 FR-177)` |
| FR-033 | L | `tests/unit/scripts/test_validate_bank.py::test_spec008_l_an_unretired_item_keeps_its_manifest_binding`<br>`tests/integration/test_spec008_l_item_life.py::test_spec008_l_removing_the_mark_serves_it_again` |
| US9-AS1 | BR | `tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_a_draft_is_a_question_in_the_import_format`<br>`tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_the_committed_drafts_are_whole_and_wait_for_review` |
| US9-AS2 | BR | `tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_the_import_refuses_a_draft` |
| FR-056 | BR | `tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_a_draft_is_a_question_in_the_import_format`<br>`tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_what_is_not_drafted`<br>`tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_unicode_statements_become_latex`<br>`tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_a_difficulty_off_the_scale_is_brought_to_its_edge` |
| FR-057 | BR | `tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_each_distractor_is_a_named_error`<br>`tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_the_same_source_gives_the_same_draft`<br>`tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_what_is_not_drafted` |
| FR-058 | BR | `tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_the_script_counts_what_it_wrote`<br>`tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_the_committed_drafts_are_whole_and_wait_for_review` |
| FR-059 | BR | `tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_the_import_refuses_a_draft`<br>`tests/unit/scripts/test_spec008_br_drafts.py::test_spec008_br_the_committed_drafts_are_whole_and_wait_for_review` |
| US11-AS1 | RG | `tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_the_bank_the_record_and_the_manifest_agree`<br>`tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_the_ci_check_accepts_only_the_recorded_regroup`<br>`tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_every_item_of_the_course_is_on_the_map` |
| US11-AS2 | RG | `tests/integration/test_spec008_rg_split.py::test_spec008_rg_the_split_keeps_the_course_rating_and_archives_the_old_row`<br>`tests/integration/test_spec008_rg_split.py::test_spec008_rg_a_second_run_finds_nothing` |
| FR-066 | RG | `tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_the_record_is_checked`<br>`tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_the_committed_record_is_the_10_map` |
| FR-067 | RG | `tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_the_manifest_takes_the_record_once`<br>`tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_the_bank_the_record_and_the_manifest_agree` |
| FR-068 | RG | `tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_only_a_recorded_change_is_allowed`<br>`tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_the_ci_check_accepts_only_the_recorded_regroup` |
| FR-069 | RG | `tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_a_rating_is_copied_to_every_new_topic`<br>`tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_the_repair_splits_the_three_courses_into_six_topics`<br>`tests/integration/test_spec008_rg_split.py::test_spec008_rg_counting_writes_nothing`<br>`tests/integration/test_spec008_rg_split.py::test_spec008_rg_the_split_keeps_the_course_rating_and_archives_the_old_row`<br>`tests/integration/test_spec008_rg_split.py::test_spec008_rg_a_second_run_finds_nothing` |
| FR-070 | RG | `tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_every_item_of_the_course_is_on_the_map`<br>`tests/unit/domain/test_spec008_rg_regroup.py::test_spec008_rg_the_report_reads_each_new_topic` |
| US10-AS1 | S11 | `tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_a_question_enters_the_bank_with_its_tags`<br>`tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_a_doubt_waits_outside_the_bank`<br>`tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_the_script_writes_and_checks_the_bank` |
| US10-AS2 | S11 | `tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_a_published_question_never_leaves` |
| FR-060 | S11 | `tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_the_closed_lists_are_enforced` |
| FR-061 | S11 | `tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_the_id_follows_the_question_not_its_place`<br>`tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_a_published_question_never_leaves` |
| FR-062 | S11 | `tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_a_question_enters_the_bank_with_its_tags`<br>`tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_the_script_writes_and_checks_the_bank` |
| FR-063 | S11 | `tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_a_doubt_waits_outside_the_bank` |
| FR-064 | S11 | `tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_the_script_writes_and_checks_the_bank`<br>`tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_nothing_to_build_is_not_an_error`<br>`tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_the_committed_bank_is_the_generators_output` |
| FR-065 | S11 | `tests/unit/scripts/test_spec008_s11_bank.py::test_spec008_s11_the_catalogue_names_the_course_once_it_has_a_bank` |
| US12-AS1 | PC | `tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_an_assigned_item_is_copied_with_its_topic`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_the_course_is_in_the_catalogue_and_calculo_stays` |
| US12-AS2 | PC | `tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_a_new_question_enters_with_its_demand` |
| FR-071 | PC | `tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_the_course_is_in_the_catalogue_and_calculo_stays` |
| FR-072 | PC | `tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_an_assigned_item_is_copied_with_its_topic`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_the_planners_decisions_win_over_the_assignment`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_an_assignment_off_the_map_or_without_its_item_is_a_problem`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_a_new_question_enters_with_its_demand`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_the_id_follows_the_question_not_its_place`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_a_new_question_is_checked`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_a_doubt_waits_outside_the_bank`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_a_published_item_never_leaves`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_the_script_writes_and_checks_the_bank`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_the_committed_bank_is_the_generators_output` |
| FR-073 | PC | `tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_every_item_of_the_course_is_on_the_map`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_a_new_question_is_checked`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_an_assignment_off_the_map_or_without_its_item_is_a_problem`<br>`tests/unit/scripts/test_validate_bank.py::test_spec008_pc_the_validator_checks_the_11_map` |
| FR-074 | PC | `tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pc_the_report_reads_each_topic` |
| US13-AS1 | O11 | `tests/unit/scripts/test_build_olympiad_bank.py::test_spec008_o11_the_committed_olympiad_11_holds_the_11_course_reals_and_functions` |
| FR-075 | O11 | `tests/unit/domain/test_spec008_o_olympiad.py::test_spec008_o11_olympiad_11_takes_only_reals_and_functions_from_the_11_course`<br>`tests/unit/domain/test_spec008_o_olympiad.py::test_spec008_o_each_grade_takes_its_semillero_and_its_colegio_group`<br>`tests/unit/scripts/test_build_olympiad_bank.py::test_spec008_o_each_bank_is_its_grades_sources_copied`<br>`tests/unit/scripts/test_build_olympiad_bank.py::test_spec008_o11_the_committed_olympiad_11_holds_the_11_course_reals_and_functions` |
| US14-AS1 | TG | `tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_the_committed_bank_is_the_generators_output`<br>`tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_encargo_03_fills_the_two_empty_topics`<br>`tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_a_new_question_enters_with_its_id_tag_and_image` |
| US14-AS2 | TG | `tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_the_olympiads_copy_the_new_questions` |
| FR-076 | TG | `tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_the_base_comes_first_as_written`<br>`tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_the_script_writes_and_checks_the_bank`<br>`tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_the_committed_bank_is_the_generators_output`<br>`tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_a_published_item_never_leaves` |
| FR-077 | TG | `tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_a_new_question_enters_with_its_id_tag_and_image`<br>`tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_a_new_question_is_checked_against_the_10_map`<br>`tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_a_published_item_never_leaves`<br>`tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_the_script_writes_and_checks_the_bank` |
| FR-078 | TG | `tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_encargo_03_fills_the_two_empty_topics`<br>`tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_a_new_question_is_checked_against_the_10_map`<br>`tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_tg_the_olympiads_copy_the_new_questions` |
| US15-AS1 | OP | `tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_a_practice_question_enters_its_grades_olympiad`<br>`tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_the_committed_banks_hold_every_reviewed_question` |
| US15-AS2 | OP | `tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_a_doubt_waits_outside_the_bank`<br>`tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_the_script_writes_the_images_and_checks_them` |
| FR-079 | OP | `tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_a_practice_question_enters_its_grades_olympiad`<br>`tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_the_id_follows_the_question_not_its_place`<br>`tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_a_practice_question_is_checked`<br>`tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_a_repeated_question_or_a_bad_file_name_is_a_problem`<br>`tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_a_doubt_waits_outside_the_bank`<br>`tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_the_script_writes_the_images_and_checks_them`<br>`tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_the_committed_banks_hold_every_reviewed_question`<br>`tests/unit/scripts/test_build_olympiad_bank.py::test_spec008_o_the_committed_olympiad_banks_pass_the_check` |
| FR-080 | OP | `tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_a_practice_question_is_checked`<br>`tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_the_committed_banks_hold_every_reviewed_question`<br>`tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_the_report_reads_each_practice_topic` |
| FR-082 | RC | `tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_rc_rate_of_change_reaches_the_maps_goals_in_10`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_rc_rate_of_change_reaches_the_maps_goals_in_11` |
| US16-AS1 | RC | `tests/unit/scripts/test_spec008_tg_bank.py::test_spec008_rc_rate_of_change_reaches_the_maps_goals_in_10`<br>`tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_rc_rate_of_change_reaches_the_maps_goals_in_11` |
| FR-083 | EL | `tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_el_exponential_and_sequences_reach_the_maps_goals` |
| US17-AS1 | EL | `tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_el_exponential_and_sequences_reach_the_maps_goals` |
| FR-084 | PE | `tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pe_polar_and_error_reach_the_maps_goals` |
| US18-AS1 | PE | `tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_pe_polar_and_error_reach_the_maps_goals` |
| FR-081 | OP | `tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_a_published_practice_item_never_leaves`<br>`tests/unit/scripts/test_spec008_op_bank.py::test_spec008_op_the_script_writes_the_images_and_checks_them` |
| FR-085 | FC | `tests/unit/domain/test_spec008_fc_fichas.py::test_spec008_fc_a_ficha_is_read_into_its_sections`<br>`tests/unit/domain/test_spec008_fc_fichas.py::test_spec008_fc_a_ficha_off_the_format_is_refused`<br>`tests/unit/domain/test_spec008_fc_fichas.py::test_spec008_fc_the_file_name_carries_the_id_and_a_subtopic_has_one_ficha`<br>`tests/unit/domain/test_spec008_fc_fichas.py::test_spec008_fc_blocks_keep_paragraphs_lists_and_formulas_apart`<br>`tests/unit/domain/test_spec008_fc_fichas.py::test_spec008_fc_every_committed_ficha_follows_the_format` |
| FR-086 | FC | `tests/integration/test_spec008_fc_fichas_api.py::test_spec008_fc_the_map_lists_a_topics_fichas` |
| FR-087 | FC | `tests/integration/test_spec008_fc_fichas_api.py::test_spec008_fc_a_ficha_opens_for_who_may_open_the_map`<br>`tests/unit/domain/test_spec008_fc_fichas.py::test_spec008_fc_the_student_never_receives_an_internal_code` |
| FR-088 | FC | `tests/integration/test_spec008_fc_fichas_api.py::test_spec008_fc_a_practice_item_names_its_ficha` |
| US19-AS1 | FC | `tests/integration/test_spec008_fc_fichas_api.py::test_spec008_fc_the_map_lists_a_topics_fichas` |
| US19-AS2 | FC | `tests/integration/test_spec008_fc_fichas_api.py::test_spec008_fc_a_ficha_opens_for_who_may_open_the_map` |
| US19-AS3 | FC | `tests/integration/test_spec008_fc_fichas_api.py::test_spec008_fc_a_practice_item_names_its_ficha` |
| FR-090 | LE | `tests/unit/domain/test_spec008_le_lecciones.py::test_spec008_le_a_lesson_is_read_into_its_sections`<br>`tests/unit/domain/test_spec008_le_lecciones.py::test_spec008_le_a_lesson_off_the_format_is_refused`<br>`tests/unit/domain/test_spec008_le_lecciones.py::test_spec008_le_lessons_and_fichas_share_the_folder_apart`<br>`tests/unit/domain/test_spec008_le_lecciones.py::test_spec008_le_every_committed_lesson_follows_the_format` |
| FR-091 | LE | `tests/integration/test_spec008_fc_fichas_api.py::test_spec008_le_the_map_lists_a_topics_lesson_first` |
| FR-092 | LE | `tests/integration/test_spec008_fc_fichas_api.py::test_spec008_le_a_lesson_opens_for_who_may_open_the_map`<br>`tests/unit/domain/test_spec008_le_lecciones.py::test_spec008_le_the_student_never_receives_an_internal_code`<br>`tests/unit/domain/test_spec008_le_lecciones.py::test_spec008_le_blocks_read_a_table` |
| US20-AS1 | LE | `tests/integration/test_spec008_fc_fichas_api.py::test_spec008_le_the_map_lists_a_topics_lesson_first` |
| US20-AS2 | LE | `tests/integration/test_spec008_fc_fichas_api.py::test_spec008_le_a_lesson_opens_for_who_may_open_the_map` |
| FR-093 | RM | `tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_rm_the_route_is_read_in_the_maps_order`<br>`tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_rm_a_route_off_the_closed_lists_is_refused`<br>`tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_rm_the_committed_map_holds_every_subtopic_once` |
| FR-094 | RM | `tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_rm_step_states_follow_the_answers`<br>`tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_rm_the_student_never_receives_an_internal_code`<br>`tests/integration/test_spec008_rm_ruta_api.py::test_spec008_rm_the_map_carries_the_route` |
| FR-095 | RM | `tests/integration/test_spec008_rm_ruta_api.py::test_spec008_rm_practice_narrows_to_a_subtopic` |
| FR-096 | RM | `frontend/e2e/route-map.spec.ts › dibuja la ruta de 11.° por unidades y abre la hoja de un paso (spec 008 FR-096)` |
| US21-AS1 | RM | `tests/integration/test_spec008_rm_ruta_api.py::test_spec008_rm_the_map_carries_the_route` |
| US21-AS2 | RM | `tests/integration/test_spec008_rm_ruta_api.py::test_spec008_rm_answers_complete_a_step` |
| US21-AS3 | RM | `tests/integration/test_spec008_rm_ruta_api.py::test_spec008_rm_practice_narrows_to_a_subtopic` |
| US21-AS4 | RM | `tests/integration/test_spec008_rm_ruta_api.py::test_spec008_rm_the_map_carries_the_route` |
| FR-097 | RM | `tests/integration/test_spec008_rm_ruta_api.py::test_spec008_rm_a_lesson_marked_read_completes_its_step`<br>`tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_rm_step_states_follow_the_answers`<br>`frontend/e2e/route-map.spec.ts › «Terminé la lección» marca la lección leída y vuelve al mapa (spec 008 FR-097)` |
| US21-AS5 | RM | `tests/integration/test_spec008_rm_ruta_api.py::test_spec008_rm_a_lesson_marked_read_completes_its_step` |
| FR-103 | ES | `tests/unit/domain/test_spec008_c_catalogue.py::test_spec008_c_every_bank_course_has_a_block_and_a_name`<br>`tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_every_item_is_on_the_closed_lists_with_one_demand_tag`<br>`tests/integration/test_spec008_c_courses.py::test_spec008_c_synced_courses_keep_their_block_and_name` |
| FR-104 | ES | `tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_the_banks_are_the_generators_output` |
| FR-105 | ES | `tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_every_item_is_on_the_closed_lists_with_one_demand_tag` |
| FR-106 | ES | `tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_every_subtopic_has_items_and_two_hard_ones` |
| FR-107 | ES | `tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_the_copies_keep_their_source_id_and_the_sources_keep_their_items`<br>`tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_a_copy_takes_the_maps_place_and_keeps_the_image`<br>`tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_a_map_id_names_one_subtopic` |
| FR-108 | ES | `tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_every_subtopic_has_its_ficha` |
| US23-AS1 | ES | `tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_the_banks_are_the_generators_output`<br>`tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_every_subtopic_has_items_and_two_hard_ones`<br>`tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_no_subtopic_is_mostly_routine` |
| US23-AS2 | ES | `tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_every_subtopic_has_its_ficha` |
| FR-109 | ES | `tests/unit/domain/test_spec008_es_ruta.py::test_spec008_es_the_statistics_map_holds_every_subtopic_once`<br>`tests/unit/domain/test_spec008_es_ruta.py::test_spec008_es_a_statistics_step_carries_no_note_or_map_id`<br>`tests/unit/domain/test_spec008_es_ruta.py::test_spec008_es_every_statistics_step_is_shown_with_the_real_bank` |
| FR-110 | ES | `tests/unit/scripts/test_spec008_es_bank.py::test_spec008_es_no_subtopic_is_mostly_routine` |
| FR-111 | LI | `tests/unit/domain/test_spec008_le_lecciones.py::test_spec008_li_a_picture_line_is_an_image_block`<br>`tests/unit/domain/test_spec008_le_lecciones.py::test_spec008_li_every_lesson_opens_with_a_prompted_picture` |
| FR-112 | LI | `tests/unit/domain/test_spec008_le_lecciones.py::test_spec008_li_a_picture_not_drawn_yet_is_left_out` |
| FR-117 | EU | `tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_rm_step_states_follow_the_answers`<br>`tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_eu_each_unit_opens_on_its_own_and_done_steps_stay_done`<br>`tests/integration/test_spec008_rm_ruta_api.py::test_spec008_rm_the_map_carries_the_route` |
| FR-118 | EU | `tests/integration/test_spec008_rm_ruta_api.py::test_spec008_eu_a_locked_step_is_refused` |
| FR-119 | EU | `frontend/e2e/route-map.spec.ts › el cartel abre la escena de la unidad y un paso bloqueado no se abre (spec 008 FR-117, FR-119)` |
| FR-120 | EU | `tests/unit/test_served_images.py::test_every_picture_the_code_names_exists`<br>`frontend/e2e/route-map.spec.ts › el cartel abre la escena de la unidad y un paso bloqueado no se abre (spec 008 FR-117, FR-119)` |
| US24-AS1 | EU | `frontend/e2e/route-map.spec.ts › el cartel abre la escena de la unidad y un paso bloqueado no se abre (spec 008 FR-117, FR-119)` |
| US24-AS2 | EU | `tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_eu_each_unit_opens_on_its_own_and_done_steps_stay_done`<br>`tests/integration/test_spec008_rm_ruta_api.py::test_spec008_rm_answers_complete_a_step` |
| US24-AS3 | EU | `tests/integration/test_spec008_rm_ruta_api.py::test_spec008_eu_a_locked_step_is_refused` |
| FR-121 | PU | `frontend/e2e/route-map.spec.ts › el mapa abre con la portada del curso y la escena con la imagen de su unidad (spec 008 FR-121, FR-122)`<br>`frontend/e2e/route-map.spec.ts › la escena de la unidad de conteo de Estadística 11.° abre con la imprenta de Pip y su imagen (spec 008 FR-121, FR-127)` |
| FR-122 | PU | `frontend/e2e/route-map.spec.ts › el mapa abre con la portada del curso y la escena con la imagen de su unidad (spec 008 FR-121, FR-122)`<br>`tests/unit/test_served_images.py::test_every_picture_the_code_names_exists` |
| US25-AS1 | PU | `frontend/e2e/route-map.spec.ts › el mapa abre con la portada del curso y la escena con la imagen de su unidad (spec 008 FR-121, FR-122)` |
| FR-123 | HN | `frontend/e2e/route-map.spec.ts › la escena de la unidad 1 de Trigonometría trae su historia y sus preguntas de «Antes de entrar» (spec 008 FR-123, FR-124)` |
| FR-124 | HN | `frontend/e2e/route-map.spec.ts › la escena de la unidad 1 de Trigonometría trae su historia y sus preguntas de «Antes de entrar» (spec 008 FR-123, FR-124)` |
| FR-125 | HN | `tests/unit/domain/test_spec008_hn_historia.py::test_spec008_hn_the_entry_scenes_are_told_by_katia_and_keep_their_history` |
| US26-AS1 | HN | `frontend/e2e/route-map.spec.ts › la escena de la unidad 1 de Trigonometría trae su historia y sus preguntas de «Antes de entrar» (spec 008 FR-123, FR-124)` |
| FR-126 | HP | `tests/unit/domain/test_spec008_hn_historia.py::test_spec008_hn_the_entry_scenes_are_told_by_katia_and_keep_their_history`<br>`frontend/e2e/route-map.spec.ts › la escena de la unidad de límites de Precálculo trae la granja de Martha y acepta la coma decimal (spec 008 FR-123, FR-124, FR-126)` |
| FR-127 | HE | `tests/unit/domain/test_spec008_hn_historia.py::test_spec008_hn_the_entry_scenes_are_told_by_katia_and_keep_their_history`<br>`frontend/e2e/route-map.spec.ts › la escena de la unidad de conteo de Estadística 11.° abre con la imprenta de Pip y su imagen (spec 008 FR-121, FR-127)` |
| FR-128 | VE | `tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_ve_best_run_counts_consecutive_answers`<br>`tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_ve_a_run_completes_a_step_the_share_has_not`<br>`tests/integration/test_spec008_rm_ruta_api.py::test_spec008_ve_four_right_in_a_row_complete_a_step` |
| FR-129 | VE | `tests/integration/test_spec008_rm_ruta_api.py::test_spec008_ve_a_step_does_not_serve_its_last_answers_again` |
| US27-AS1 | VE | `tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_ve_a_run_completes_a_step_the_share_has_not`<br>`tests/integration/test_spec008_rm_ruta_api.py::test_spec008_ve_four_right_in_a_row_complete_a_step` |
| US27-AS2 | VE | `tests/integration/test_spec008_rm_ruta_api.py::test_spec008_ve_a_step_does_not_serve_its_last_answers_again` |
| FR-130 | VP | `tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_vp_every_subtopic_step_holds_eight_live_questions` |
| US28-AS1 | VP | `tests/unit/domain/test_spec008_rm_ruta.py::test_spec008_vp_every_subtopic_step_holds_eight_live_questions` |
| FR-131 | PD | `tests/integration/test_spec008_pd_teacher_route.py::test_spec008_pd_the_teacher_reads_a_students_steps`<br>`frontend/e2e/spec008-pd-teacher-route.spec.ts › el panel del estudiante muestra sus pasos del mapa de 10.° y 11.° (spec 008 FR-131)` |
| FR-132 | PD | `tests/integration/test_spec008_pd_teacher_route.py::test_spec008_pd_the_teacher_reads_a_groups_steps`<br>`tests/integration/test_spec008_pd_teacher_route.py::test_spec008_pd_an_empty_group_still_names_its_steps` |
| FR-133 | PD | `tests/unit/test_spec008_pd_rule_text.py::test_spec008_pd_the_step_sheet_states_both_rules` |
| US29-AS1 | PD | `tests/integration/test_spec008_pd_teacher_route.py::test_spec008_pd_the_teacher_reads_a_students_steps`<br>`frontend/e2e/spec008-pd-teacher-route.spec.ts › el panel del estudiante muestra sus pasos del mapa de 10.° y 11.° (spec 008 FR-131)` |
| US29-AS2 | PD | `tests/integration/test_spec008_pd_teacher_route.py::test_spec008_pd_the_teacher_reads_a_groups_steps` |
| US29-AS3 | PD | `tests/unit/test_spec008_pd_rule_text.py::test_spec008_pd_the_step_sheet_states_both_rules` |
| FR-134 | CX | `tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_cx_calculus_extras_are_in_the_bank_and_the_cards` |
| US30-AS1 | CX | `tests/unit/scripts/test_spec008_pc_bank.py::test_spec008_cx_calculus_extras_are_in_the_bank_and_the_cards` |
| FR-139 | DE | `tests/unit/scripts/test_spec008_de_diagnostico.py::test_spec008_de_entry_topics_are_for_reserved_items_only` |
| FR-140 | DE | `tests/unit/scripts/test_spec008_de_diagnostico.py::test_spec008_de_a_new_question_may_be_reserved` |
| FR-141 | DE | `tests/unit/scripts/test_spec008_de_diagnostico.py::test_spec008_de_the_approved_diagnostic_is_in_both_banks` |
| FR-142 | DE | `tests/unit/scripts/test_spec008_de_diagnostico.py::test_spec008_de_equations_are_kept_whole_and_chains_aligned` |
| US31-AS1 | DE | `tests/unit/scripts/test_spec008_de_diagnostico.py::test_spec008_de_the_approved_diagnostic_is_in_both_banks` |
| US23-AS3 | ES | `tests/unit/domain/test_spec008_es_ruta.py::test_spec008_es_every_statistics_step_is_shown_with_the_real_bank` |
| FR-098 | SM | `tests/unit/scripts/test_spec008_sm_bank.py::test_spec008_sm_a_question_off_the_lists_or_the_template_is_refused` |
| FR-099 | SM | `tests/unit/scripts/test_spec008_sm_bank.py::test_spec008_sm_hand_items_first_then_the_new_questions`<br>`tests/unit/scripts/test_spec008_sm_bank.py::test_spec008_sm_a_published_question_never_leaves_the_bank`<br>`tests/unit/scripts/test_spec008_sm_bank.py::test_spec008_sm_the_committed_banks_are_the_generators_output` |
| FR-100 | SM | `tests/unit/scripts/test_spec008_sm_bank.py::test_spec008_sm_each_course_reaches_its_goals` |
| FR-101 | SM | `tests/unit/scripts/test_spec008_sm_bank.py::test_spec008_sm_no_new_question_repeats_one_already_written` |
| FR-113 | SO | `tests/unit/scripts/test_spec008_sm_bank.py::test_spec008_so_geometry_semillero_carries_oblique_triangles_and_conics`<br>`tests/unit/scripts/test_spec008_sm_bank.py::test_spec008_so_a_borrowed_copy_follows_its_source`<br>`tests/unit/scripts/test_build_olympiad_bank.py::test_spec008_o_each_bank_is_its_grades_sources_copied` |
| US22-AS1 | SM | `tests/unit/scripts/test_spec008_sm_bank.py::test_spec008_sm_hand_items_first_then_the_new_questions`<br>`tests/unit/scripts/test_spec008_sm_bank.py::test_spec008_sm_each_course_reaches_its_goals` |
| US22-AS2 | SM | `tests/unit/scripts/test_spec008_sm_bank.py::test_spec008_sm_the_olympiads_copy_the_new_questions` |
| FR-102 | EN | `tests/unit/domain/test_spec008_le_lecciones.py::test_spec008_le_every_topic_opens_with_its_entry_lesson`<br>`tests/unit/domain/test_spec008_le_lecciones.py::test_spec008_le_every_committed_lesson_follows_the_format` |
