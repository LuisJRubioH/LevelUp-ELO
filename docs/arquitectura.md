# Arquitectura — referencia vigente

State of the redesign, built in the development copy `Oulad_redesing` and transferred to this
repository (`main` deploys), as of **2026-09-07**; deployment notes updated 2026-10-08.

Este documento sustituye a `v2-tecnico.md` y `v2-plan.md`, que describen mayo de 2026 y se
conservan solo por trazabilidad. Aquí hay tres cosas: **qué se decidió y por qué**, **qué límites
tiene el sistema hoy**, y **what a deployment must provide** (the transfer itself:
[transfer.md](transfer.md)). Las reglas operativas cortas viven en
[AGENTS.md](../AGENTS.md); esto es el porqué detrás de ellas.

Origen: la [auditoría de arquitectura del 2026-09-05](auditoria-arquitectura-2026-09-05.md).

---

## Forma del sistema

Monolito modular. Un proceso FastAPI sirve la API y los WebSockets; the React frontend is a static
build served separately. La auditoría concluyó que **conservar el monolito es lo razonable** y que no hay
nada que justifique separar servicios: los problemas eran de integridad y de coordinación, no de
tamaño.

```
src/domain/          aritmética y reglas. Sin I/O, sin librerías externas, sin capas superiores.
src/application/     casos de uso. Importa domain/. NUNCA infrastructure/.
src/infrastructure/  repositorios, storage, clientes de IA, el calibrador isotónico.
src/interface/       Streamlit (V1).
api/                 FastAPI (V2). Junto con interface/, es la CAPA DE COMPOSICIÓN.
```

Las dos primeras líneas están **comprobadas**, no solo escritas:
`tests/unit/test_architecture_layers.py` recorre cada módulo de `domain/` y `application/` y falla
si aparece un import prohibido. Se añadió porque no lo estaban: los servicios importaban el cliente
de IA de infraestructura y el calibrador —que carga un pickle de disco— vivía en `domain/`.

**La composición es explícita.** `api/routers/student.py::_make_service` y
`src/interface/streamlit/app.py` son los únicos sitios que resuelven infraestructura y se la
inyectan a los servicios. Un servicio recibe lo que necesita; no lo va a buscar.

---

## El motor ELO

### One stored rating per student, course and topic (spec 001)

A student's rating lives in one row of `student_course_topic_elo`, keyed by the course's id and
the topic within that course. Nothing else is state:

- the **course rating** is the mean of the student's topic ratings in that course, and the
  **overall rating** the mean of the rated courses of the student's current level and grade — both
  derived by `RatingReadService`, never stored; with no rated course the overall rating is
  "pending diagnostic", never a number;
- `student_topic_elo` and `users.current_elo` are **legacy**: kept, read only by the one-time
  reconciliation that turned eligible legacy rows into approximate baselines with provenance;
- `attempts` is a **log** — history and analytics, never a source of the rating.

Five paths write, each exactly once: diagnostic (sets), answer with a valid time (sets),
teacher-validated procedure (adds), finished PvP match (adds to every rated topic of the course),
reconciliation (inserts once). The single display rule — round half up to a whole number, label
from that number — lives in `src/domain/elo/ranks.py`; screens render what the API returns.

**Why.** The old single-name key mixed topics, course ids and course names; 23 topic labels are
shared across courses and several course names equal topic labels, so one row could hold two
different things. Earlier still, ratings were rebuilt from `attempts` on read, re-applying
procedure deltas on every read and losing diagnostic baselines.

Tests: those named `spec001`, on both engines where storage is involved (spec 001 § Traceability).

### Responder es una unidad de trabajo

`save_answer_transaction(user_id, item_id, compute, ...)` does not receive a precomputed
result: it receives the **calculation**, and reads the item's own (course, topic) rating. El repositorio abre la transacción, bloquea, lee, llama a
`compute(state)` y persiste, todo dentro de la misma transacción.

- PostgreSQL: `SELECT ... FOR UPDATE` sobre `users` y después sobre `items`, **siempre en ese
  orden** — un orden fijo es lo que evita que dos transacciones se crucen en un deadlock.
- SQLite: `BEGIN IMMEDIATE`, que toma el lock de escritura *antes* de leer.

`compute` lo aporta `StudentService` y contiene la aritmética de dominio. **No debe hacer I/O**:
corre con una conexión del pool tomada y filas bloqueadas.

**Por qué.** El vector de rating y la dificultad del ítem se leían fuera de la transacción y se
escribían después. Dos respuestas concurrentes del mismo alumno partían del mismo rating y una
borraba el efecto de la otra. La atomicidad de las escrituras no arregla una lectura obsoleta.

### Reintentos que no duplican

El cliente reintenta los POST ante errores de red y 502/503/504. Si el servidor confirmó y se
perdió la respuesta, el reintento llegaría como una respuesta nueva. Por eso `/answer` acepta una
cabecera `Idempotency-Key`: la clave se persiste con el intento bajo una restricción única, y un
reintento con la misma clave devuelve el resultado guardado en vez de mover el rating otra vez.
No se deduplica por estudiante+ítem, porque volver a practicar el mismo ítem es legítimo.
With a key, the first response and every retry return the attempt values **as persisted**, so they
are identical even where PostgreSQL stores attempt values in 4 bytes; the rating itself keeps full
precision (spec 001, FR-012a).

### Qué NO mueve el ELO

- El **modo examen**. `/exam/submit` es evaluativo: califica y no toca el rating, en ningún bloque.
- El `ai_proposed_score` de un procedimiento. Solo la nota del docente (`teacher_score`) lo mueve.
- Un intento con `time_taken` fuera de [3s, 600s]. Se guarda para analítica, marcado
  `elo_valid=0`, y no altera el rating. An explicit 0 counts as outside the window; only an absent
  time is read as 30 s (spec 001, FR-008a). The response reports before = after.

### El factor K

Practice uses `K = 32 × (RD / 350)`, with RD from 350 down to 30 (`rating_delta`, `next_rd`
in `src/domain/elo/model.py`) — the same formula feeds the answer preview. The unused dynamic K
was removed in spec 001. PvP uses a fixed K = 24 on the match result (`pvp_deltas`).

---

## Concurrencia y procesos

### Un solo proceso, y comprobado

`_lobby` y `_matches` (`api/websocket/pvp.py`) y `_rooms` (`notifications.py`) viven en memoria del
proceso. Con dos procesos cada uno tiene su propio lobby: dos jugadores del mismo curso conectados
a procesos distintos **no se emparejan nunca**, y un evento llega solo a los sockets locales. Sin
excepción, sin log, sin nada visible.

Por eso `settings.validate_runtime()` **rechaza el arranque** en producción si
`WEB_CONCURRENCY > 1`, y `render.yaml` lo fija en `"1"`. Es una restricción declarada, no un
accidente.

Lo que sí trasciende al proceso ya está resuelto: las partidas se persisten en `pvp_matches`, y las
que un reinicio deja huérfanas —el cronómetro vive en el proceso que creó la partida— las cierra
`expire_stale_pvp_matches()` como `abandoned`, sin tocar ELO, al preparar el esquema.

La gracia de 20 s de un jugador que se desconecta (spec 007 FR-042) y su token `resume` también
viven en memoria: un reinicio durante una gracia la pierde, y la partida termina como `abandoned` /
`orphaned` por el barrido, sin cambio de rating — nunca como abandono de un jugador.

### Nada bloqueante en el event loop

Los repositorios son síncronos. Toda llamada desde un `async def` va por `asyncio.to_thread(...)`,
y **nunca** con `_lock` tomado: el lock del lobby cubre el traspaso en memoria y nada más. Una
consulta a la base con el lock tomado congela el emparejamiento de todos los cursos a la vez, y el
backoff del pool agotado (que duerme) lo haría con el event loop entero.

`notify_sync` usa el loop registrado al arrancar (`bind_event_loop`). Buscarlo desde el hilo del
threadpool —donde FastAPI corre los endpoints `def`— fallaba siempre, y la notificación se
descartaba en silencio.

---

## Persistencia

### Dual DB

SQLite y PostgreSQL mantienen **API pública idéntica**. Cualquier cambio en uno se replica en el
otro; `python scripts/db_sync_check.py` es obligatorio antes de un commit que toque repositorios.

Ese verificador compara texto, firmas y DDL: **no demuestra equivalencia de resultados**. Para eso
están los fixtures `repo` y `client` de `tests/integration/conftest.py`: cada test que los usa
corre sobre SQLite y, si `POSTGRES_TEST_DATABASE_URL` apunta a una base local desechable, también
sobre PostgreSQL. El job `test-postgres` de CI levanta un PostgreSQL efímero y ejecuta
`tests/integration/` completo. Los tests de `tests/api/` corren solo sobre SQLite; un endpoint se
prueba sobre los dos motores con el fixture `client`.

### Migraciones

Solo aditivas: `ALTER TABLE ADD COLUMN IF NOT EXISTS`. Nunca `DROP` ni cambios de tipo.

El bootstrap (`_bootstrap_schema`: esquema + seeds + backfills) corre **solo si `RUN_MIGRATIONS` ≠ 0**.
En despliegue lo aplica `scripts/migrate.py` como proceso aparte y el proceso web lleva
`RUN_MIGRATIONS=0`.

**Por qué separado.** `_migrate_db()` toma `pg_try_advisory_lock`, que es un lock de **sesión**.
Sobre el pooler de transacciones de Supabase (puerto 6543) la sesión física no sobrevive al commit,
así que el lock puede acabar liberándose desde otra sesión y dejar de proteger nada. El script usa
`MIGRATION_DATABASE_URL` — el pooler de sesión (5432). La conexión directa de Supabase también
sirve para el lock, pero su host solo tiene IPv6 (salvo el complemento IPv4), y ni Render ni los
runners de GitHub llegan a IPv6.

### Pool de conexiones

`ThreadedConnectionPool(1, 5)`. Nunca `conn.close()`: siempre `put_connection(conn)`, porque cerrar
destruye la conexión y agota el pool. No subir `maxconn` en el free tier de Supabase.

---

## Contratos

`src/application/interfaces/repositories.py` declara lo que cada servicio llama **de verdad**.
Antes declaraba métodos inexistentes (`get_item`, `get_available_items`, `get_teacher_groups`,
`get_group_students`, `get_student_attempts`, `save_procedure_score`) y omitía los que sí se usan:
era decoración con sintaxis de contrato.

`tests/unit/application/test_repository_contracts.py` lo comprueba en las dos direcciones: todo lo
declarado existe en ambos motores con los mismos nombres de parámetro, y todo
`self.repository.<algo>` que un servicio invoca está declarado. La segunda es la que atrapa el
olvido normal.

`RepoDep` está tipado con `IRepository` (la unión de los tres roles), no con `object`. No cubre
todos los métodos que usan los routers; cubre el núcleo y ancla el test.

---

## Seguridad

- **Datos canónicos.** `/answer` identifica el ítem por id y toma **todo** lo académico de la base:
  dificultad, tópico, RD y opciones. El cliente solo aporta identificación, respuesta y telemetría.
  Antes podía enviar una dificultad alterada, o comparar la solución de un ítem mientras se
  persistía otro identificador.
- **La respuesta correcta nunca viaja al frontend.** Ni en `/answer` ni en `/exam/submit`. Al
  responder se colorea solo la opción elegida.
- **WebSockets.** `authenticate_access_token` es la política común de REST y WS: exige
  `type=access`, cuenta activa y docente aprobado. Además, la sala se autoriza contra el usuario
  (`student_{id}` propio, `teacher_{id}` propio, `group_{id}` del alumno o del docente dueño); PvP
  exige rol estudiante y matrícula en el curso.
- Contraseñas con Argon2id, migración transparente desde SHA-256 legacy.
- Bucket `procedimientos` privado; las imágenes se sirven por bytes, nunca por URL pública.
- Claves de IA solo en variables de entorno del backend. Nunca en la base ni en logs.

---

## Observabilidad

`/api/health` es **readiness**, no liveness: ejecuta una consulta mínima y devuelve **503** si la
base no responde o si los límites no se pueden aplicar. El health check del despliegue apunta ahí,
así que una instancia con la persistencia caída no recibe tráfico. El arranque no traga el error de
inicialización.

Si Redis (el almacén de los límites) falla con el proceso en marcha, los límites se cuentan en
memoria con los mismos valores y `/api/health` responde **200** con `"limits": "degraded"`; al
volver, lo contado en memoria se suma a Redis (spec 004 E6; [transfer.md](transfer.md) § 3.2). El
health check de Render solo mira el código, así que el estado degradado lo ve un monitor que lea el
cuerpo.

---

## Despliegue

`main` deploys (Vercel for the SPA, Render for the API). This section is the runtime contract
that deployment must meet; the step-by-step transfer is [transfer.md](transfer.md). The templates
here (`render.yaml`, `frontend/vercel.json`) assume Render for the API, a static host for the SPA
and Supabase for PostgreSQL and Storage.

### Variables de entorno del backend

| Variable | Para qué |
|---|---|
| `DATABASE_URL` | Tráfico normal — pooler de transacciones (6543) |
| `MIGRATION_DATABASE_URL` | Solo `scripts/migrate.py` — pooler de sesión (5432; la conexión directa solo tiene IPv6) |
| `RUN_MIGRATIONS` | `0` en el proceso web: el esquema lo aplica el paso previo |
| `WEB_CONCURRENCY` | `1`, obligatorio — ver § Un solo proceso |
| `JWT_SECRET_KEY` | ≥32 caracteres, random |
| `CORS_ORIGINS` | JSON with the frontend's exact origin. Sin `localhost` en producción |
| `RATE_LIMIT_STORAGE_URI` | Redis/Valkey. `memory://` está prohibido en producción |
| `SUPABASE_URL` / `SUPABASE_KEY` | Bucket `procedimientos` |
| `SYSTEM_AI_API_KEY` | IA. Sin ella la IA degrada con gracia y el resto funciona |
| `ADMIN_USER` / `ADMIN_PASSWORD` | Seed del administrador |

`validate_runtime()` falla el arranque si alguna de las críticas está mal. Es deliberado: mejor no
arrancar que arrancar en un estado que nadie va a notar.

### Orden de arranque

In the `render.yaml` template, `startCommand` is `python scripts/migrate.py && uvicorn api.main:app ...`. Primero migra en un
proceso corto que termina, después sirve. Si la migración falla, uvicorn no arranca y el health
check no pasa — fallo visible en lugar de esquema viejo sirviendo tráfico.

`preDeployCommand` sería el sitio natural para la primera mitad, pero **Render no lo ofrece en
instancias free**. Al pasar a un plan de pago, moverlo allí.

### Verificación antes de un commit

```bash
python scripts/db_sync_check.py                                  # obligatorio si tocas repos
python scripts/validate_bank.py                                  # si tocas items/
ADMIN_PASSWORD=testadmin123 python -m pytest tests/ --ignore=tests/e2e -q
cd frontend && pnpm install --frozen-lockfile && pnpm run build
```

---

## Capacidad

**Objetivo: 20–30 estudiantes concurrentes.** Medido el 2026-09-07 con
`python scripts/measure_capacity.py`, que corre el ciclo real
(`/next-question` → `/answer`) con N estudiantes en hilos.

### Lo que cuesta atender a un estudiante

**26 CPU-ms por petición**, estable entre 24 y 32 en todos los escenarios (8 y 30 estudiantes,
con y sin pausa). Es el número que se traslada a otra máquina: el reloj de un portátil no dice
nada sobre una vCPU compartida, pero el trabajo de Python hay que hacerlo en los dos sitios.

Un estudiante genera **2 peticiones por pregunta** (pedirla y responderla). A 20 s por pregunta
—ritmo normal en práctica de matemáticas— son 0,1 peticiones/s por estudiante.

| CPU | peticiones/s | estudiantes a 20 s/pregunta | a 5 s/pregunta |
|---|---|---|---|
| 0.1 vCPU (free) | 3,8 | ~38 | ~11 |
| 0.5 vCPU | 19 | ~190 | ~53 |
| 1 vCPU | 38 | ~380 | ~105 |

La sensibilidad al ritmo es enorme: el mismo hardware pasa de 38 estudiantes a 11 solo con que
respondan cuatro veces más rápido. Un examen cronometrado o un repaso a contrarreloj caen en la
columna de la derecha.

Es un **suelo optimista**: SQLite local, sin red, sin el pool de PostgreSQL y con una CPU más
rápida que 0.1 vCPU compartida. La realidad solo puede ser peor.

### Qué limita de verdad

En orden, y ninguno es el código:

1. **El spin-down del free tier** (if the final host sleeps idle services). Render, for example, apaga un servicio free tras 15 minutos sin tráfico y
   tarda ~1 minuto en volver. En una clase eso es el primer estudiante de cada sesión esperando
   un minuto delante de una pantalla de carga. Es la razón más fuerte para salir del free.
2. **0.1 vCPU compartida.** La tabla dice que da para el objetivo a ritmo normal, pero sin
   margen: una ráfaga (todos entran a la vez al empezar la clase) no tiene dónde absorberse.
3. **Un solo proceso.** No es un límite de capacidad sino de arquitectura — ver R18. Mientras
   siga, no se puede compensar con más workers.
4. **El pool de 5 conexiones.** A 3,8 peticiones/s con ~100 ms de base por petición, la
   ocupación media es de 0,4 conexiones. **No es el cuello a esta escala**, y no hay que tocarlo.

### La cola de escritura

`/answer` da p50 ≈ 50–110 ms pero p95 ≈ 1,1 s cuando varios responden en el mismo instante. Es la
unidad de trabajo serializándose (R16), y en la medición está exagerado por dos motivos: SQLite
usa un lock de escritura **global** —PostgreSQL solo bloquea la fila del estudiante y la del
ítem—, y el arranque sincronizado de los hilos crea un rebaño que ningún grupo real reproduce.

Si en producción esa cola resulta molesta, el siguiente ajuste es **quitar el `FOR UPDATE` sobre
`items` y volver la dificultad un delta relativo**: eso elimina la contención entre estudiantes
distintos (que hoy compiten por el mismo ítem cuando el selector los manda al mismo sitio) sin
tocar la serialización por estudiante, que es la que protege el rating. Se paga con que la
dificultad del ítem deja de ser serialmente equivalente — aceptable en una calibración que
converge despacio. **No está hecho: hace falta medirlo contra PostgreSQL antes**, porque la cola
que se ve aquí es en buena parte de SQLite.

### Recomendación

Para 20–30 estudiantes en clase, subir a una instancia de pago. No por CPU —la tabla dice que
0.1 vCPU llega a ritmo normal— sino por **el spin-down y la falta de margen para ráfagas**. El
código no es lo que hay que optimizar todavía.

### Ensayo de carga de una prueba (spec 006 LT)

`measure_capacity.py` mide el coste de la práctica en proceso. Para una fase de la olimpiada, con
cientos de estudiantes presentando la misma prueba, está `scripts/load_test_exam.py`: por la API
HTTP real, cada estudiante inventado entra con su documento, abre la prueba, guarda cada respuesta
al marcarla, una parte se cae a mitad y la retoma, sube la foto del procedimiento y envía. El
informe da, por paso, los percentiles 50/95/99 y los errores, y un veredicto (p95 de guardar una
respuesta ≤ 1 s, de iniciar ≤ 3 s, de enviar ≤ 5 s; ningún 5xx; todos enviaron).

```bash
python scripts/load_test_exam.py local --students 300 --postgres   # servidor y base propios
LOAD_ADMIN_USER=admin LOAD_ADMIN_PASSWORD=… python scripts/load_test_exam.py prepare \
    --base-url https://<ensayo> --confirm <ensayo> --students 400 --plan ensayo.json
python scripts/load_test_exam.py run --plan ensayo.json --confirm <ensayo> --ramp 120
```

Nunca contra producción: rechaza `levelup-elo.onrender.com` y todo `*.vercel.app` (el frontend
reenvía `/api` a producción). El ensayo que vale es contra un entorno con el mismo plan de Render
y una base Supabase aparte; en local solo da el suelo. Medido en local el 2026-12-05 (PostgreSQL,
300 estudiantes en 60 s): todo respondido, p95 de guardar 0,53 s y de enviar 1,36 s. Con 350 en
30 s, el límite global de ingresos (300 por minuto) rechazó 116 ingresos que se reintentaron: si
una institución hace entrar a todos a la vez, conviene escalonar la entrada o subir
`RATE_LIMIT_LOGIN_GLOBAL`.

---

### Ensayo de una clase de 40 (2026-12-24)

Copia local con PostgreSQL 16, un proceso uvicorn con los flags de `render.yaml`, Redis para los
límites y el proceso encerrado en un cgroup de 512 MB. 40 estudiantes importados a un grupo de
Trigonometría entran en 2 minutos y practican pasos de la ruta (lección T10.A0, luego
`next-question` → pensar 10–30 s → `answer` → `stats` y `map` en paralelo, como la práctica desde
PR 334); la docente tiene el panel abierto (`dashboard` y `groups/{id}/route` cada minuto). Cada
pregunta cuesta 4 peticiones y unas 35 transacciones (map 3, next-question 9, answer 12, stats
11); el panel, 20 y 24.

| Escenario | p50 por petición | p95 | Panel docente | Preguntas por estudiante en 20 min |
|---|---|---|---|---|
| 0.1 CPU, base local | 3–4 s | 12–14 s | 25–60 s (un timeout) | ~29 |
| 0.5 CPU, base local | 0,02–0,04 s | ≤ 0,1 s | 0,5–1,5 s | ~51 |
| 0.5 CPU, base a 2 ms (10 min) | 0,1 s | ≤ 0,3 s | 1–2 s | — |
| 0.5 CPU, base a 30 ms (10 min) | 1,2–1,9 s | 5–8 s | 10–42 s | — |

Con 0.1 CPU nada falla pero la CPU está saturada todo el tiempo (98 % de los periodos con
throttle); la memoria no pasó de 250 MB. Con 0.5 CPU sobra CPU, y lo que decide es la distancia
a la base: a 30 ms de ida y vuelta cada pregunta suma ~100 viajes. Render y Supabase deben estar
en la misma región; los `[TIMING]` del log de producción dicen cuánto tarda una consulta simple.
Subir el pool a 15 (solo en la copia) empeoró el caso de 30 ms con la base ociosa; no está
explicado (quizá el `FOR UPDATE` sobre `items` de la sección anterior, con 40 estudiantes en los
mismos pasos) y no conviene tocar `maxconn` sin medirlo contra Supabase.

El mismo ensayo encontró que el socket de notificaciones se cerraba a los ~50 s con 1011
(spec 004 FR-100, entrega LC).

## Límites conocidos

Lo que **no** está resuelto, a propósito y con el criterio para cerrarlo.

| Límite | Estado | Qué haría falta |
|---|---|---|
| **Una sola instancia** | Declarado y forzado: `WEB_CONCURRENCY=1` y, en producción, un candado de archivo del servidor que impide un segundo worker (`api/single_process.py`, spec 007 FR-052). Una segunda máquina no se detecta: `render.yaml` declara una instancia. La gracia de reconexión de la Liga y sus tokens `resume` (spec 007 FR-042) viven en memoria: un reinicio los pierde | Matchmaking atómico sobre almacén compartido (el Redis del rate limiting ya está), pub/sub para eventos, la gracia y los tokens en ese almacén, y el despertar entre procesos que hoy es un `asyncio.Event` local. Criterio: dos instancias con usuarios en cada una deben emparejarse y recibir sus eventos. |
| **Equivalencia PostgreSQL** | Cubierta en CI, no en local | El job `test-postgres` corre la rama PostgreSQL de las pruebas de ELO. Localmente hace falta Docker. |
| **Router de estudiante de ~1.500 líneas** | Sin tocar | La auditoría dice que el tamaño no es un defecto por sí solo. Extraer diagnóstico y examen a casos de uso cuando haya que cambiarlos, no antes. |
| **Capacidad** | Medida — ver § Capacidad | Objetivo acordado: 20–30 estudiantes concurrentes. El cuello es la instancia, no el código. |
| **`CLAUDE.md` no está versionado** | `.gitignore:27` | Un clon limpio no lo obtiene. `AGENTS.md` es la fuente versionada; no apoyar reglas obligatorias en `CLAUDE.md`. |
| **Skills de autoría de nodos** | Solo locales (`.claude/skills/`, gitignoreado) | Igual: un clon no los tiene. |
| **PDF de las guías** | Obsoletos (mayo 2026) | La fuente de verdad son `guia-estudiante.md` y `guia-docente.md`. |

---

## Cambios que esta ronda introdujo

Por si algo se comporta distinto a como recordabas:

1. `save_answer_transaction` cambió de firma: `(user_id, item_id, topic, compute, ...)`.
   `process_answer` **no** cambió, así que los llamadores siguen igual.
2. `get_latest_elo_by_topic` lee `student_topic_elo` y ya no reconstruye desde `attempts`.
3. El delta de un procedimiento y el de una partida de PvP se aplican una sola vez, al validar y al
   cerrar respectivamente.
4. El proceso web ya no migra.
5. `StudentService.get_socratic_help()` se borró: no lo llamaba nadie (V2 usa `api/routers/ai.py`).
6. `IsotonicCalibrator` se movió a `src/infrastructure/ml/calibration.py` y se inyecta.
7. `src/interface/streamlit/app.py` pasaba `enable_cognitive_modifier` a un constructor que ya no
   lo aceptaba: **V1 no arrancaba**. Corregido.
