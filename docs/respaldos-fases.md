# Copias de seguridad de cada fase de la olimpiada

Spec 006 BK. Este es el procedimiento del día de cada fase. Una copia solo cuenta cuando se ha
restaurado: cada copia se hace con `backup` y se prueba con `verify`.

**Qué se copia.** La base de la aplicación (esquema `public`: cuentas, intentos, respuestas,
calificaciones a mano, hojas en papel) y las fotos del bucket `procedimientos` (procedimientos y
respuestas abiertas de los exámenes).

**Qué no se copia.** Los esquemas propios de Supabase (`auth`, `storage`), la configuración de
Render y Vercel, y las copias diarias de Supabase, que siguen como están.

**Datos de estudiantes.** La copia los contiene, así que nunca va al repositorio, al correo ni a
un chat.

## Preparar una vez

- **Herramientas.**
  - `pg_dump` y `pg_restore` 17 o más nuevos: el servidor de Supabase usa PostgreSQL 17.
  - `gpg` (Git Bash en Windows ya lo trae).
  - Python con `requirements-api.txt`.
  - Un PostgreSQL local para las pruebas de restauración.
- **Variables de entorno.**
  - `MIGRATION_DATABASE_URL`: el *session pooler* de Supabase, puerto 5432 (docs/transfer.md).
    El script solo lee.
  - `SUPABASE_URL` y `SUPABASE_KEY`: la clave que ya usa la API, que debe poder leer el bucket
    privado.
  - `BACKUP_PASSPHRASE`: 12 caracteres o más. Guárdala en un gestor de contraseñas, **separada
    de las copias**. Sin ella no hay manera de abrir una copia.
- **Dónde guardar las copias.** En dos lugares: el disco cifrado del organizador y una unidad
  externa o la nube institucional. Solo se guarda el archivo `.gpg`.
- **Cuánto tiempo.** Hasta que las actas de la olimpiada estén firmadas y pase el plazo de
  reclamaciones. Después se borran.
- **El número de cada prueba de la fase.** Marca las pruebas en el panel de exámenes, como para el
  tablero. El enlace al tablero lleva sus números: `/teacher/board?templates=41,42`.

## Las cuatro copias de una fase

| Momento | Etiqueta | Para qué |
|---|---|---|
| Antes de abrir, con las pruebas creadas y asignadas | `fase N, antes` | volver al punto de partida |
| A mitad de la fase (opcional, si dura varias horas) | `fase N, en curso` | no perder lo ya respondido |
| Al cerrar la ventana, un par de minutos después de la hora de cierre | `fase N, cierre` | los intentos tal como llegaron |
| Cuando el comité termina de calificar las abiertas, antes de publicar la clasificación y las actas | `fase N, calificada` | las notas que valen |

Los dos minutos de la copia de cierre son para que el barrido califique los intentos que se
quedaron sin tiempo.

La copia **en curso** puede hacerse con estudiantes respondiendo. El volcado y sus cuentas se
toman en la misma instantánea de la base, así que coinciden.

## Hacer una copia y probarla

Desde la raíz del repositorio, en Git Bash. En PowerShell, cada variable se define con
`$env:NOMBRE = "valor"`.

```bash
python scripts/backup_phase.py backup --database-url "$MIGRATION_DATABASE_URL" --out fase1-antes-20270315 --label "fase 1, antes" --templates 41,42 --bucket --encrypt
```

La copia queda en un solo archivo, `fase1-antes-20270315.tar.gz.gpg`. El script lo descifra una
vez para comprobarlo y luego borra la carpeta sin cifrar.

Anota el `sha256` que imprime al final: con él se reconoce el archivo más adelante.

Para probarla, crea una base vacía en el PostgreSQL local:

```bash
createdb copia_prueba
```

Restaura la copia en ella:

```bash
python scripts/backup_phase.py verify --backup fase1-antes-20270315.tar.gz.gpg --scratch-url postgresql://<usuario>@localhost:5432/copia_prueba
```

Y bórrala al terminar:

```bash
dropdb copia_prueba
```

La prueba termina en `RESULT: PASS`. Comprueba cuatro cosas:

1. Que ningún archivo cambió.
2. Que la base se restaura sin errores.
3. Que cada tabla tiene las mismas filas y el mismo contenido que se registró al copiar.
4. Que el resumen de cada prueba coincide, y que cada foto citada está en la copia del bucket
   con su huella.

**Una revisión a ojo.** El resumen de cada prueba aparece al hacer la copia: entregas, sin
tiempo, en papel, abiertas, fotos y cambios de nota. Compáralo con la pantalla de resultados del
docente.

**Copia solo de la base.** Si se hizo sin `--bucket`, porque las fotos se copiaron aparte, se
prueba con `--database-only`. Sin esa opción, una copia que cita fotos y no las trae no pasa.

## Si algo falla

- **Falla `backup`.** Vuelve a hacer la copia en una carpeta nueva. No borres la copia anterior
  que sí pasó.
- **Falla `verify`.** La copia no sirve. La salida dice qué tabla, archivo o foto no coincide.
  Haz otra copia de inmediato y pruébala.
- **`pg_dump` dice que su versión es más vieja que el servidor.** Instala las herramientas
  cliente de PostgreSQL 17.
- **La base de prueba no está vacía.** El script se niega a restaurar. Usa otra con `createdb`.
- **Necesitas volver la base de producción a una copia.** No lo hace este script: es una
  operación destructiva que hace solo el dueño del proyecto, con el servicio de Render
  suspendido, siguiendo `docs/transfer.md` § 4.1. El formato del archivo cifrado es el mismo.
