# Guía del docente

Qué ve, qué puede hacer y qué decisiones toma un docente en Oulad.

---

## 1 · Entrar por primera vez

Tu cuenta la crea el **administrador** de la plataforma: el registro público está
cerrado por defecto. Es a propósito: un docente ve datos de menores de edad, así
que el alta no es automática.

Si en tu institución el registro público está abierto, puedes registrarte
eligiendo rol **docente**, pero tu cuenta queda pendiente hasta que un
administrador la aprueba. Mientras tanto puedes entrar pero no ves grupos.

La consola está pensada para **escritorio** (1280 px). La vista de estudiante es
la que está pensada para celular.

**Cuenta de observador (solo lectura).** En la olimpiada, el docente de una
institución que no organiza puede recibir del administrador una cuenta de
observador de su institución. Con ella no hay consola: entra a **Mi institución**,
donde ve, de los estudiantes cuyo grupo es de su institución, la **participación**
(respuestas de los últimos 30 días y última actividad), los **resultados de las
pruebas** asignadas a esos grupos (intentos enviados y la nota que cuenta; un
simulacro aparece marcado como «no cuenta») y los **cambios manuales** de las
preguntas abiertas: cuándo, de qué a qué y por qué — nunca quién calificó, ni el
código de la respuesta, porque el procedimiento se califica a ciegas. No puede
cambiar nada, no tiene grupos y no descarga datos. Ve solo a su institución. En la pestaña
**Informe** lee el mismo informe por institución que la docente descarga.

---

## 2 · Grupos

Un estudiante sin grupo no aparece en tu dashboard. Tres formas de que entre:

**Creado por el administrador en tu grupo.** El administrador crea las cuentas de
los estudiantes —una por una o importando el listado del formulario de
inscripción— y les asigna el grupo al crearlas. También puede crear grupos a tu
nombre. En ese caso no tienes que hacer nada.

**Invitaciones de un solo uso.** Creas el grupo y, en su panel,
generas tantas invitaciones como estudiantes vayas a recibir (hasta 50 a la vez).
Le das una a cada estudiante, que la pega en Materias: la primera persona que la
usa entra al grupo y nadie más puede volver a usarla. Las que nadie usa vencen a
los 30 días, y puedes anular una antes de que la usen. La lista te dice cuáles
siguen sin usar, quién usó cada una, cuáles vencieron y cuáles anulaste. **La
invitación funciona entre niveles**: puedes meter a un estudiante de Universidad
en un grupo de Colegio si tiene sentido para tu curso. Los códigos reutilizables
de antes ya no sirven.

**Reasignación por el administrador.** Si alguien entró al grupo equivocado, el
admin lo mueve. Queda **auditado** — quién, cuándo y de dónde a dónde.

Los nombres de grupo se normalizan: no puedes tener dos que solo se diferencien
en mayúsculas o tildes.


**Exhibición de la Liga.** En «Grupos», el botón «Exhibición de la Liga» abre una exhibición
de una de tus materias por el tiempo que elijas (de 10 minutos a 8 horas), por ejemplo mientras
se califica la final de la olimpiada. Mientras esté abierta, tus estudiantes de esa materia ven
«Jugar la exhibición» en la Liga y se enfrentan con estudiantes de cualquier institución. Ninguna
partida de exhibición cambia el ELO. Puedes terminarla antes con «Terminar»; las partidas en
curso acaban normalmente.
---

## 3 · Dashboard — leer el grupo

Está ordenado por datos, no por decoración: primero los gráficos, después las
acciones.

**Por estudiante:**

- **ELO en el tiempo** — la curva. Lo que buscas no es que suba siempre, sino que
  **se estabilice**: al principio se mueve mucho porque el sistema todavía no lo
  conoce.
- **Radar por tema** — dónde está fuerte y dónde no. Es lo más accionable de la
  pantalla: dice qué repasar con esa persona.
- **Conversaciones con KatIA** — un resumen de cada conversación: si la superó,
  cuántos turnos tomó y en qué tipo de dificultad estaba. **No ves el texto**: se
  borra cuando la conversación se cierra. Sirve para ver dónde se atascó de
  verdad, no dónde falló la respuesta.
- **Ranking dentro del grupo**.
- **Análisis con IA** — un resumen pedagógico bajo demanda. Es un apoyo, no un
  diagnóstico; contrástalo con el radar.

**Métricas de uso del grupo:** tiempo promedio por pregunta, tasa de abandono,
temas más trabajados y distribución horaria de la actividad.

> **Los estudiantes de prueba están marcados** (`is_test_user`) y se excluyen de
> las exportaciones. No los borres: sostienen los tests de la plataforma.

### Cómo leer el ELO sin malinterpretarlo

- **Es por tema, no global.** Un promedio de 1.200 puede esconder 1.600 en
  fracciones y 800 en potencias. Mira siempre el radar antes de concluir.
- **Bajar no siempre es empeorar.** Si un estudiante subió de nivel, empieza a
  recibir preguntas más difíciles y el puntaje se ajusta. Lo preocupante es una
  caída sostenida en un tema concreto.
- **Comparar dos estudiantes por ELO global es la lectura más floja disponible.**
  Compara trayectorias, no cifras de un día.

---

## 4 · Procedimientos manuscritos

El circuito completo:

1. El estudiante sube foto o PDF de su procedimiento.
2. La IA lo revisa y propone una nota de 0 a 100 con observaciones paso a paso.
3. **Tú pones la nota oficial.** La de la IA nunca toca el ELO — es una lectura
   previa para que no partas de cero.
4. Al calificar, el ELO del estudiante se ajusta con `(nota − 50) × 0,2`: un 100
   suma 10 puntos, un 0 resta 10, un 50 no mueve nada.
5. Al estudiante le llega el aviso en el momento.

Si el estudiante lo **reenvía**, vuelve a tu cola y su nota conserva la
calificación anterior hasta que califiques otra vez; entonces solo se aplica la
diferencia (un 80 que recalificas con 30 resta 10, no 4). Al guardar ves el
efecto real en la nota, que puede ser menor si llegó a 0. Cada calificación queda
en el historial del procedimiento.

Si el estudiante lo reenvía mientras lo tienes abierto, al guardar verás «El
estudiante reenvió este procedimiento; revisa el envío nuevo antes de calificar.»:
no se guarda nada y la cola se recarga con el archivo nuevo para que lo califiques.

Los procedimientos calificados antes de esta versión no mueven la nota si los
recalificas: no se sabe cuánto les sumó la calificación anterior. Se revisan uno
por uno con el administrador.

El sistema calcula una **huella SHA-256** de cada archivo:
- el mismo estudiante no puede subir dos veces el mismo archivo, ni para el mismo
  ejercicio ni para otro;
- el archivo de otro estudiante queda calificado con 0 automáticamente y aparece
  en **Copias detectadas**, debajo de la cola, sin nombrar a quien lo subió primero.

Las imágenes viven en almacenamiento **privado** — se sirven por bytes
autenticados, nunca por un enlace público que se pueda reenviar.

---

## 5 · Exámenes

Puedes armar exámenes propios y asignarlos a un grupo: eliges las preguntas del
banco, defines el tiempo y lo publicas. El estudiante los ve en su pantalla de
Exámenes junto a la opción «Estándar (auto)», que arma la plataforma sola.

Los resultados quedan por plantilla.

**Preguntas abiertas.** Una plantilla puede llevar, después de la opción múltiple,
preguntas abiertas de dos clases:

- **Respuesta corta** (una palabra o un número): escribes las respuestas
  aceptadas y la plataforma la califica al enviar, sin IA, contando las formas
  equivalentes (mayúsculas, tildes y espacios no importan; 2,5 = 2.5 = 5/2).
- **Procedimiento**: el estudiante resuelve en su hoja, sin su nombre, y sube una
  foto. La IA propone un nivel de 0 a 3 en comprensión, estrategia, ejecución y
  justificación (hasta 12 puntos); **la propuesta no cuenta hasta que tú decides**.

En la tarjeta de la plantilla, **Revisar abiertas** muestra cada respuesta por su
**código** (`R-000123`), nunca por el nombre del estudiante: la respuesta corta con
su calificación automática, el procedimiento con su foto y la propuesta de la IA. Es
el mismo código que el estudiante escribe en su hoja: si la foto trae otro, no es de
esa respuesta. Si dos respuestas traen la misma foto, la cola lo avisa («Misma foto
que…») y la exportación también.
Toda calificación que pones a mano — decidir un procedimiento o cambiar una
calificación automática o anterior — **pide un motivo** y queda registrada con
quién, cuándo, la calificación anterior y la nueva. El estudiante ve que fue a mano,
cuándo y por qué (no quién), y la exportación lleva el mismo registro: es lo que
garantiza la transparencia ante los estudiantes y las instituciones.

**Los exámenes no mueven el ELO**, ni el estándar ni el tuyo: califican y nada más.

**La respuesta correcta nunca viaja al navegador del estudiante**, ni durante el
examen ni al enviarlo. Al responder solo se colorea la opción que eligió.

**Intentos y simulacros.** En el formulario de la plantilla, «Intentos y calificación»
fija cuántos intentos tiene cada estudiante (1 a 5, o ilimitados): con más de uno cuenta
la mejor nota. Un intento se gasta al enviarlo o cuando se le acaba el tiempo sin enviar;
en ese caso se califica con lo que el estudiante dejó guardado (las opciones marcadas, las
respuestas cortas y la foto del procedimiento si la subió), y aparece en los resultados y en
la cola como cualquier envío.
Marca **Simulacro** para una prueba de práctica que no cuenta para la clasificación ni
para las actas. El **peso de las preguntas abiertas** dice cuánto pesan en la nota (60 %
en la final de la olimpiada); la opción múltiple pesa el resto. Cuando alguien empieza
el examen, estas reglas ya no cambian: duplica la plantilla para cambiarlas.

**Clasificación.** En el formulario, «Clasificación» dice cuántos estudiantes de cada
institución y grado pasan (por ejemplo 3 en la fase 1 y 1 en la fase 2; 0 si solo quieres el
orden), qué hacer con un empate en el último cupo —que clasifiquen todos los empatados, como en
la fase 1, o aplicar los desempates del reglamento: puntaje en las abiertas, luego en las
preguntas más difíciles, luego la nota de la fase anterior— y cuál es la **fase anterior**. El
botón **Clasificación** de cada examen muestra una tabla por institución y grado con la nota que
cuenta, los desempates y quién clasifica. Mientras quede un procedimiento por calificar, esa
tabla dice «Provisional». Si un examen nombra una fase anterior, solo lo ven y lo presentan los
clasificados de esa fase, y solo cuando su tabla está cerrada: califica los procedimientos a
tiempo. Un empate que no resuelven los desempates queda marcado para que lo decida la mesa.
Estas reglas se pueden cambiar en cualquier momento.

**Tablero de la final.** En «Exámenes», «Tablero de la final» te deja elegir las pruebas de la
final (una por grado) y abre el tablero en otra pestaña para proyectarlo. **En vivo** muestra cada
institución con sus finalistas identificados solo con un código —sin nombre ni grado— y los aciertos
de opción múltiple que llevan, y se actualiza cada pocos segundos; arriba aparece el peso de la
opción múltiple y de las abiertas. Las abiertas no se muestran hasta la premiación. **Premiación**
pide el criterio del premio mayor (mayor porcentaje, opción A, o mayor distancia sobre el promedio
de su grado, opción B) y revela los tres primeros de cada grado y el premio mayor. Si falta
calificar algún procedimiento, dice cuántas notas faltan y no muestra ningún nombre. Un empate que
no resuelven las abiertas ni las preguntas más difíciles aparece como «empate» para el problema de
desempate.

**Actas.** En la ventana de **Clasificación**, «Acta PDF» descarga el acta para imprimir y
firmar, y «Acta Excel» la misma tabla para trabajar: por institución y grado, con el puesto,
la nota que cuenta, los desempates, los intentos y el estado, y una observación si el intento
se envió al agotarse el tiempo o si alguna nota se puso a mano. Si alguna tabla sigue
provisional, el acta dice «BORRADOR». Tu acta lleva el nombre visible de cada estudiante; la que
descarga el administrador (menú «Actas») lleva además su documento de identidad.

**Coorganizadores.** En la tarjeta de una prueba tuya, «Coorganizadores» te deja elegir, por su
nombre, a otras docentes aprobadas que te ayudan con ella; puedes agregarlas también a otras de tus
pruebas a la vez (las de una fase o las de la final). Una coorganizadora califica las preguntas
abiertas —su calificación queda registrada con su nombre— y ve los resultados, la clasificación,
el acta y el tablero; no edita la prueba, no la asigna, no la duplica ni la archiva. En su lista de
exámenes la ve marcada «Coorganizas · de» y tu nombre, y puede dejarla cuando quiera. Tú la quitas
desde la misma ventana.

**Hojas en papel (plan extraordinario).** Si el día de la final la sala no puede presentar la
prueba en Oulad, «Hojas en papel» en la tarjeta de la prueba prepara una hoja por finalista: elige
a los finalistas y pulsa «Preparar e imprimir». Cada hoja es un intento sorteado como si empezara
en el celular —o el intento que ya llevaba en el celular, con las mismas preguntas—, lleva su
nombre, su institución y su código del tablero, las opciones con letra en su orden, un recuadro por
respuesta corta y cada procedimiento en una hoja aparte que solo lleva su código (no el nombre).
Mientras la hoja espera, el finalista no puede presentar la prueba en línea, el tablero lo muestra
«en papel» y la clasificación sigue provisional. Al terminar, «Digitar» pide la letra marcada en
cada pregunta, el texto de cada respuesta corta y, por procedimiento, la foto de su hoja o «en
blanco»; «Revisar» te muestra todo antes de guardar. La hoja queda calificada como cualquier
intento, marcada «papel», y los procedimientos pasan a «Revisar abiertas» por su código. Si notas
después una letra mal digitada, «Corregir» la cambia con un motivo; la corrección queda registrada
con quién, cuándo, antes y después, y el acta la cuenta. Tú y tus coorganizadoras pueden preparar,
digitar y corregir.

**Una prueba distinta en cada intento.** En «Preguntas de opción múltiple por intento»
escribe cuántas preguntas toma cada intento (0 = todas las seleccionadas). La plantilla
pasa a ser un banco: cada intento sortea ese número con dificultad comparable (una de
cada franja de dificultad) y una pregunta abierta de cada tipo, y prefiere las que el
estudiante no ha visto. Selecciona al menos el triple de preguntas para que dos intentos
no se parezcan.

**Materias de Olimpiada.** Para la Olimpiada Municipal hay una materia por grado,
«Olimpiada 6.°» … «Olimpiada 11.°», en el bloque Semillero: solo la ven los
estudiantes de Semillero de ese grado. Su banco mezcla el Semillero del grado y
Colegio (6.° y 7.°: Aritmética básica; 8.°: Álgebra básica y Evaluar para Avanzar
8.°; 9.°: Álgebra básica; 10.° y 11.°: Trigonometría y Álgebra básica), y las
preguntas inéditas de las pruebas se agregan reservadas: solo aparecen en tus
plantillas. Sus lecciones son las de Álgebra básica, con el mismo avance. Los grupos
de cada institución y grado los crea el administrador en un solo paso (Grupos → «Crear
grupos en bloque»), ya con la materia Olimpiada del grado, antes de importar a los
inscritos.
Al cerrar la olimpiada, el administrador termina el acceso de las otras instituciones en
un paso (Grupos → «Fin del acceso por institución»). Marca las instituciones, sin la propia,
y escribe el último día. Antes de aplicarlo revisa, por institución, cuántas cuentas toman ese
día y cuántas conservan uno anterior. Los usuarios de prueba no se tocan.

---

## 6 · Exportar

Dos formatos, ambos filtrados para excluir a los usuarios de prueba:

- **CSV** — intentos en plano, una fila por respuesta.
- **XLSX** — seis hojas: Intentos, Matrículas (con la columna
  `cursos_matriculados`), Procedimientos, KatIA (conversaciones contadas por
  curso, tema y resultado, sin texto), Liga (respuestas de las partidas por
  estudiante, tema y pregunta) y Abiertas (cada respuesta abierta de tus
  plantillas con su calificación, si se puso a mano, el motivo y la fecha).

Sirven para llevarlos a Excel, a SPSS o a lo que uses para calificar.


**Informe por institución.** En «Exportar datos», elige una de las instituciones de tus grupos
y descarga su informe en PDF o Excel, para enviárselo al cierre. Trae cada prueba que diste a sus
grupos: cuántos presentaron, la nota media y los clasificados, y el porcentaje de acierto por
pensamiento matemático y por pregunta, siempre junto al de todo el municipio (sin nombrar otras
instituciones). Las preguntas aparecen por su número (P1, P2…), con su tema y su nivel, nunca
con su enunciado, porque son preguntas reservadas. Al final, el uso de la plataforma de cada
estudiante en los últimos 90 días: respuestas, días con práctica y última actividad. El
pensamiento de cada pregunta se deduce de su tema; si el comité ve uno mal clasificado, se
corrige en la tabla de la plataforma.
---

## 7 · Las lecciones guiadas de Álgebra básica

Además de la práctica adaptativa, **Álgebra básica** tiene una ruta de 60
lecciones narradas que va de conjuntos numéricos a factorización.

Lo que conviene saber para no interpretarlas mal:

- **No mueven el ELO.** Son para construir el concepto; el rating se mueve
  practicando. Un estudiante puede llevar media ruta y tener el ELO donde estaba.
- **Se desbloquean en orden.** Cada lección abre la siguiente.
- **Cada lección abre con tres preguntas y cierra con otras tres del mismo tipo,
  con otros casos.** Las del principio **no se corrigen** a propósito — son la
  línea base. La comparación entre las dos tomas es lo que dice si la pantalla
  sirvió.
- **Cada lección trae un ejemplo mal resuelto a propósito**, con el error más
  común del tema. Si un estudiante te dice que «la plataforma tiene un ejercicio
  malo», probablemente sea ese: está señalado con color de advertencia y el
  ejercicio siguiente lo corrige.
- **Cada error tiene nombre y ruta de repaso.** Cuando un estudiante se equivoca
  se guarda qué error concreto cometió, y el sistema sabe qué lección se lo
  enseña.

El detalle completo (los 60 nodos, el error que caza cada uno) está en
[ruta-de-aprendizaje.md](ruta-de-aprendizaje.md).

**Pendiente conocido:** solo el primer nivel tiene pantalla de cierre
diagnóstico. Los otros terminan en su último concepto sin recoger qué quedó
flojo.

---

## 8 · El diagnóstico de entrada

La primera vez que un estudiante abre una materia, la plataforma le pide 10
preguntas para fijar su punto de partida por tema.

Dos cosas que vale la pena decirle al grupo antes:

- **«No lo sé» es una respuesta válida y no penaliza.** Adivinar sí distorsiona
  el punto de partida hacia arriba y le deja ejercicios más duros de la cuenta.
- **No es una nota.** No genera intentos ni entra en tu dashboard como
  evaluación.

Se puede rehacer.

---

## 9 · Qué NO hace la plataforma

Para no prometerlo en clase:

- **No califica procedimientos sola.** La IA propone; tú decides.
- **No sustituye la clase.** Elige el ejercicio del tamaño correcto; no explica
  el tema desde cero salvo en las lecciones guiadas de Álgebra básica.
- **KatIA no da respuestas.** Está construida para no hacerlo, y hay una
  verificación que descarta su respuesta si se le escapa la solución.
- **El ELO no es una nota.** Es una estimación de nivel que se mueve sola. Usarlo
  como calificación directa premia la constancia por encima del aprendizaje.

---

## 10 · Si algo falla

- Un estudiante que reporta que **perdió un examen**: revisa antes de repetírselo
  — hay borrador local y reintento automático, casi siempre está guardado.
- **Reportes técnicos** de estudiantes llegan al administrador, no a ti.
- Un **ítem sospechoso** (opciones repetidas, enunciado ambiguo, 0 % de acierto
  con muchos intentos) se recalibra o se retira. Pásalo a quien mantenga el
  banco: hay un validador que corre en cada cambio.
